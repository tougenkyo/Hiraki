#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
画像対称化プレビューアプリ
画像を読み込んで、任意の垂直線を軸とした左右対称画像をリアルタイムでプレビューし、保存できるアプリケーション
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import tkinterdnd2 as tkdnd
from PIL import Image, ImageTk, ImageOps, ImageGrab
import os
import io
import sys
import math
import json
import configparser
import threading
import time

UI_FONT = 'Yu Gothic UI'

# 設定・翻訳ファイルは起動場所に関係なくこのスクリプトと同じフォルダに置く
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TRANSLATIONS_DIR = os.path.join(BASE_DIR, 'translations')

class TranslationManager:
    """多言語対応管理クラス"""

    def __init__(self):
        self.current_language = 'ja'
        self.translations = {}
        self.ensure_translation_files()
        self.load_translations()

    def ensure_translation_files(self):
        """翻訳ファイルが存在しない場合は作成"""
        os.makedirs(TRANSLATIONS_DIR, exist_ok=True)

        ja_translations = {
            "window_title": "画像対称化プレビューアプリ",
            "language_label": "言語:",
            "open_file_button": "画像ファイルを開く",
            "paste_button": "クリップボードから貼り付け",
            "scroll_zoom_label": "スクロールで拡大",
            "rotation_label": "回転:",
            "main_view_label": "元画像",
            "axis_hint": "赤い線をドラッグ：対称軸を調整　右ドラッグ：表示位置を移動",
            "area_hint": "ドラッグ：範囲を指定　Esc：やめる",
            "select_area": "範囲指定",
            "clear_area": "範囲解除",
            "instruction_title": "ここに画像をドロップ",
            "instruction_text": "Ctrl+V でクリップボードの画像を貼り付け\n上の「画像ファイルを開く」ボタンからも選択できます",
            "left_based_label": "左側基準",
            "right_based_label": "右側基準",
            "save_button": "保存",
            "copy_button": "クリップボードにコピー",
            "copied_text": "コピーしました ✓",
            "zoom_in": "拡大",
            "zoom_out": "縮小",
            "no_image_text": "画像が選択されていません",
            "open_image": "画像ファイルを開く",
            "save_image": "画像を保存",
            "save_success": "画像が保存されました: {}",
            "save_error": "画像の保存に失敗しました: {}",
            "load_error": "画像の読み込みに失敗しました: {}",
            "copy_error": "クリップボードへのコピーに失敗しました: {}",
            "no_clipboard_image": "クリップボードに画像がありません",
            "invalid_file": "対応していないファイル形式です",
            "error_title": "エラー",
            "warning_title": "警告",
            "info_title": "お知らせ",
            "success_title": "成功",
            "file_types": [("画像ファイル", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff *.tif *.webp")]
        }

        en_translations = {
            "window_title": "Image Symmetry Preview App",
            "language_label": "Language:",
            "open_file_button": "Open Image File",
            "paste_button": "Paste from Clipboard",
            "scroll_zoom_label": "Scroll to zoom",
            "rotation_label": "Rotate:",
            "main_view_label": "Original",
            "axis_hint": "Drag red line: adjust axis   Right-drag: pan",
            "area_hint": "Drag: select area   Esc: cancel",
            "select_area": "Select area",
            "clear_area": "Clear area",
            "instruction_title": "Drop an image here",
            "instruction_text": "Press Ctrl+V to paste an image from the clipboard\nor use the \"Open Image File\" button above",
            "left_based_label": "Left-based",
            "right_based_label": "Right-based",
            "save_button": "Save",
            "copy_button": "Copy to Clipboard",
            "copied_text": "Copied ✓",
            "zoom_in": "Zoom in",
            "zoom_out": "Zoom out",
            "no_image_text": "No image selected",
            "open_image": "Open Image",
            "save_image": "Save Image",
            "save_success": "Image saved successfully: {}",
            "save_error": "Failed to save image: {}",
            "load_error": "Failed to load image: {}",
            "copy_error": "Failed to copy to clipboard: {}",
            "no_clipboard_image": "No image in the clipboard",
            "invalid_file": "Unsupported file format",
            "error_title": "Error",
            "warning_title": "Warning",
            "info_title": "Info",
            "success_title": "Success",
            "file_types": [("Image files", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff *.tif *.webp")]
        }

        # 翻訳ファイルを強制的に再作成
        with open(os.path.join(TRANSLATIONS_DIR, 'ja.json'), 'w', encoding='utf-8') as f:
            json.dump(ja_translations, f, ensure_ascii=False, indent=2)

        with open(os.path.join(TRANSLATIONS_DIR, 'en.json'), 'w', encoding='utf-8') as f:
            json.dump(en_translations, f, ensure_ascii=False, indent=2)

    def load_translations(self):
        """翻訳ファイルを読み込み"""
        try:
            for lang in ['ja', 'en']:
                with open(os.path.join(TRANSLATIONS_DIR, f'{lang}.json'), 'r', encoding='utf-8') as f:
                    self.translations[lang] = json.load(f)
        except Exception as e:
            print(f"Translation loading error: {e}")
            # デフォルト翻訳を設定
            self.translations = {
                'ja': {"window_title": "画像対称化プレビューアプリ"},
                'en': {"window_title": "Image Symmetry Preview App"}
            }

    def get_text(self, key):
        """指定されたキーの翻訳テキストを取得"""
        return self.translations.get(self.current_language, {}).get(key, key)

    def set_language(self, language):
        """言語を設定"""
        self.current_language = language

class ConfigManager:
    """設定管理クラス"""

    def __init__(self):
        self.config_file = os.path.join(BASE_DIR, 'config.ini')
        self.config = configparser.ConfigParser()
        self.load_config()

    def load_config(self):
        """設定を読み込み"""
        if os.path.exists(self.config_file):
            self.config.read(self.config_file, encoding='utf-8')

        # セクションが存在しない場合は作成
        if 'WINDOW' not in self.config:
            self.config['WINDOW'] = {
                'width': '900',
                'height': '700',
                'x': '100',
                'y': '100'
            }

        if 'GENERAL' not in self.config:
            self.config['GENERAL'] = {
                'language': 'ja'
            }

    def save_config(self):
        """設定を保存"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            self.config.write(f)

    def get_window_geometry(self):
        """ウィンドウジオメトリを取得"""
        try:
            width = self.config.getint('WINDOW', 'width')
            height = self.config.getint('WINDOW', 'height')
            x = self.config.getint('WINDOW', 'x')
            y = self.config.getint('WINDOW', 'y')
            return f"{width}x{height}+{x}+{y}"
        except:
            return "900x700+100+100"

    def set_window_geometry(self, geometry):
        """ウィンドウジオメトリを設定"""
        try:
            if 'WINDOW' not in self.config:
                self.config['WINDOW'] = {}

            size, position = geometry.split('+', 1)
            width, height = size.split('x')
            x, y = position.split('+')

            self.config['WINDOW']['width'] = width
            self.config['WINDOW']['height'] = height
            self.config['WINDOW']['x'] = x
            self.config['WINDOW']['y'] = y
        except Exception as e:
            print(f"Error setting window geometry: {e}")

    def get_language(self):
        """言語設定を取得"""
        return self.config.get('GENERAL', 'language', fallback='ja')

    def set_language(self, language):
        """言語設定を保存"""
        if 'GENERAL' not in self.config:
            self.config['GENERAL'] = {}
        self.config['GENERAL']['language'] = language

    def get_scroll_zoom(self):
        """スクロールで拡大の設定を取得"""
        return self.config.getboolean('GENERAL', 'scroll_zoom', fallback=True)

    def set_scroll_zoom(self, enabled):
        """スクロールで拡大の設定を保存"""
        if 'GENERAL' not in self.config:
            self.config['GENERAL'] = {}
        self.config['GENERAL']['scroll_zoom'] = str(bool(enabled))

    def get_paned_position(self):
        """分割位置を取得"""
        try:
            return self.config.getint('WINDOW', 'paned_position')
        except:
            return None

    def set_paned_position(self, position):
        """分割位置を保存"""
        if 'WINDOW' not in self.config:
            self.config['WINDOW'] = {}
        self.config['WINDOW']['paned_position'] = str(position)

def copy_image_to_clipboard(image):
    """画像をクリップボードにコピー（Windows: CF_DIB形式）"""
    if sys.platform != 'win32':
        raise RuntimeError("Clipboard copy is supported only on Windows")

    import ctypes
    from ctypes import wintypes

    # BMPからファイルヘッダ(14バイト)を除いたものがDIB
    output = io.BytesIO()
    image.convert('RGB').save(output, 'BMP')
    data = output.getvalue()[14:]

    user32 = ctypes.WinDLL('user32', use_last_error=True)
    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
    kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalLock.restype = ctypes.c_void_p
    kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]
    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    user32.SetClipboardData.restype = wintypes.HANDLE

    GMEM_MOVEABLE, CF_DIB = 0x0002, 8
    handle = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    pointer = kernel32.GlobalLock(handle)
    ctypes.memmove(pointer, data, len(data))
    kernel32.GlobalUnlock(handle)

    # 他のアプリがクリップボードを使用中のことがあるので少し待って再試行
    for _ in range(10):
        if user32.OpenClipboard(None):
            break
        time.sleep(0.05)
    else:
        kernel32.GlobalFree(handle)
        raise RuntimeError("Clipboard is busy")

    try:
        user32.EmptyClipboard()
        if not user32.SetClipboardData(CF_DIB, handle):
            kernel32.GlobalFree(handle)
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        user32.CloseClipboard()

def rotated_size(width, height, angle):
    """回転後の画像全体が収まるサイズ"""
    rad = math.radians(angle)
    c, s = abs(math.cos(rad)), abs(math.sin(rad))
    return (max(1, math.ceil(width * c + height * s - 1e-6)),
            max(1, math.ceil(width * s + height * c - 1e-6)))

def rotate_image(image, angle):
    """画像を時計回りに回転（全体が収まるよう広げ、余白は白で埋める）"""
    if angle % 360 == 0:
        return image
    width, height = image.size
    out_width, out_height = rotated_size(width, height, angle)
    rad = math.radians(angle)
    # 90度単位で画素がずれないよう、計算誤差を丸める
    c, s = round(math.cos(rad), 12), round(math.sin(rad), 12)
    # 出力画像の座標→元画像の座標への変換（中心同士を対応させる）
    coefficients = (c, s, width / 2 - c * out_width / 2 - s * out_height / 2,
                    -s, c, height / 2 + s * out_width / 2 - c * out_height / 2)
    return image.transform((out_width, out_height), Image.Transform.AFFINE, coefficients,
                           Image.Resampling.BICUBIC, fillcolor='white')

class ImageSymmetryApp:
    """画像対称化プレビューアプリメインクラス"""

    VIEW_KEYS = ('main', 'left', 'right')  # 上側の元画像と、下側の左右プレビュー
    ZOOM_LEVELS = (1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64)  # 全体表示に対する倍率
    MAX_ZOOM = ZOOM_LEVELS[-1]
    DRAFT_PIXELS = 1_500_000  # 回転の操作中に使う縮小画像の最大画素数
    ROTATION_SETTLE_MS = 200  # 回転の操作が止まってから高画質で描き直すまでの時間

    def __init__(self):
        # 管理クラスの初期化
        self.translation_manager = TranslationManager()
        self.config_manager = ConfigManager()

        # GUI要素の参照
        self.ui_elements = {}
        self.zoom_widgets = {}

        # 画像関連
        self.original_image = None
        self.axis_ratio = 0.5  # 対称軸の相対位置（0.0～1.0）。リサイズ・拡大時もこれを保持する
        self.image_bounds = None  # 上側キャンバスで画像が表示されている範囲
        self.main_geometry = None  # 上側キャンバスの表示倍率・表示範囲
        self.image_size = None  # 回転後の画像サイズ（座標計算はすべてこのサイズが基準）
        self.rotation = 0.0  # 回転角度（度、時計回りが正）
        self.rotation_timer = None  # 回転の操作後に高画質で描き直す予約
        self.reduced_cache = {}  # 1/2ずつ縮小した元画像（縮小段数→画像）
        self.source_cache = {}  # 上の画像に回転を反映したもの（縮小段数→画像）
        self.photos = {}  # 表示中のPhotoImage（参照を保持しないと消える）

        # 範囲指定
        # 上側: 対称にする範囲（回転後の画像座標 x0, y0, x1, y1）。外側は元のまま残す
        self.region = None
        # 下側: 保存・コピーする範囲（xは対称軸からの距離、yは画像座標）
        self.output_regions = {'left': None, 'right': None}
        self.selecting = None  # ドラッグ中の範囲指定
        self.select_vars = {}  # 「範囲指定」ボタンのON/OFF

        # 表示状態（zoom: 全体表示に対する倍率、cx/cy: 表示中心の相対位置）
        self.reset_views()

        # ドラッグ状態管理
        self.is_dragging = False  # 対称軸ドラッグ中
        self.pan = None  # 表示位置移動のドラッグ状態

        # 再描画の予約（アイドル時にまとめて1回だけ実行）
        self.render_timer = None
        self.pending_views = set()

        # UI作成
        self.create_ui()
        self.setup_events()

        # 初期設定
        language = self.config_manager.get_language()
        self.translation_manager.set_language(language)
        self.ui_elements['language_combo'].set(language)
        self.update_ui_text()

        # 分割位置を復元
        paned_position = self.config_manager.get_paned_position()
        if paned_position:
            self.root.after(200, lambda: self.main_paned.sashpos(0, paned_position))

        # 初期状態のプレビューエリア表示
        self.root.after(300, self.initialize_preview_areas)

        # 初期状態の指示テキスト表示
        self.root.after(400, self.show_instruction_text)

    @property
    def original_axis(self):
        """元画像上の対称軸位置（相対位置から計算するので表示サイズに依存しない）"""
        if self.original_image is None:
            return None
        original_axis = int(self.image_size[0] * self.axis_ratio)
        return max(1, min(self.image_size[0] - 1, original_axis))

    def create_ui(self):
        """UI要素を作成"""
        # メインウィンドウ
        self.root = tkdnd.Tk()
        self.root.title("画像対称化プレビューアプリ")
        self.root.geometry(self.config_manager.get_window_geometry())

        # 上部のツールバー
        toolbar = ttk.Frame(self.root)
        toolbar.pack(fill='x', padx=10, pady=(8, 2))

        # 左側に「画像ファイルを開く」「クリップボードから貼り付け」ボタン
        self.ui_elements['open_btn'] = ttk.Button(toolbar, command=self.select_file)
        self.ui_elements['open_btn'].pack(side='left')

        self.ui_elements['paste_btn'] = ttk.Button(toolbar, command=self.paste_from_clipboard)
        self.ui_elements['paste_btn'].pack(side='left', padx=(6, 0))

        # 右側に言語選択、その左に「スクロールで拡大」
        self.ui_elements['language_combo'] = ttk.Combobox(
            toolbar,
            values=['ja', 'en'],
            state='readonly',
            width=6
        )
        self.ui_elements['language_combo'].pack(side='right', padx=(5, 0))
        self.ui_elements['language_combo'].bind('<<ComboboxSelected>>', self.on_language_change)

        self.ui_elements['language_label'] = ttk.Label(toolbar)
        self.ui_elements['language_label'].pack(side='right')

        self.scroll_zoom_var = tk.BooleanVar(value=self.config_manager.get_scroll_zoom())
        self.ui_elements['scroll_zoom_check'] = ttk.Checkbutton(
            toolbar,
            variable=self.scroll_zoom_var,
            command=lambda: self.config_manager.set_scroll_zoom(self.scroll_zoom_var.get())
        )
        self.ui_elements['scroll_zoom_check'].pack(side='right', padx=(0, 16))

        # メイン分割ウィンドウ（上下分割）
        self.main_paned = ttk.PanedWindow(self.root, orient='vertical')
        self.main_paned.pack(fill='both', expand=True, padx=10, pady=(2, 8))

        # 上部フレーム（元画像の表示エリア）
        self.upper_frame = ttk.LabelFrame(self.main_paned)
        self.upper_frame.configure(labelwidget=self.create_view_header(self.upper_frame, 'main'))
        self.main_paned.add(self.upper_frame, weight=3)

        self.main_canvas = tk.Canvas(self.upper_frame, bg='#eceef1', highlightthickness=0)
        self.main_canvas.pack(fill='both', expand=True, padx=3, pady=3)

        # 下部フレーム（プレビューエリア）
        self.lower_frame = ttk.Frame(self.main_paned)
        self.main_paned.add(self.lower_frame, weight=1)

        preview_frame = ttk.Frame(self.lower_frame)
        preview_frame.pack(fill='both', expand=True, padx=0, pady=(5, 0))

        # プレビューエリアの最小高さを設定（pack_propagateを使用）
        preview_frame.configure(height=200)
        preview_frame.pack_propagate(False)  # サイズ固定を有効化

        # 左側基準・右側基準プレビュー
        for side in ('left', 'right'):
            frame = ttk.LabelFrame(preview_frame)
            frame.configure(labelwidget=self.create_view_header(frame, side))
            frame.pack(side=side, fill='both', expand=True,
                       padx=(0, 3) if side == 'left' else (3, 0))

            content = ttk.Frame(frame)
            content.pack(fill='both', expand=True, padx=3, pady=3)

            canvas = tk.Canvas(content, bg='#eceef1', highlightthickness=0, height=150)
            canvas.pack(fill='both', expand=True)
            setattr(self, f'{side}_canvas', canvas)

            buttons = ttk.Frame(content)
            buttons.pack(fill='x', pady=(4, 0))

            self.ui_elements[f'{side}_save_btn'] = ttk.Button(
                buttons, command=lambda s=side: self.save_image(s))
            self.ui_elements[f'{side}_save_btn'].pack(side='left', fill='x', expand=True, padx=(0, 2))

            self.ui_elements[f'{side}_copy_btn'] = ttk.Button(
                buttons, command=lambda s=side: self.copy_to_clipboard(s))
            self.ui_elements[f'{side}_copy_btn'].pack(side='left', fill='x', expand=True, padx=(2, 0))

        self.canvases = {'main': self.main_canvas, 'left': self.left_canvas, 'right': self.right_canvas}

    def create_view_header(self, parent, key):
        """枠のタイトル部分（タイトル＋倍率コンボボックス＋縮小/拡大ボタン）を作成"""
        header = ttk.Frame(parent)

        title = ttk.Label(header)
        title.pack(side='left', padx=(2, 6))

        combo = ttk.Combobox(header, width=6, values=[self.format_zoom(z) for z in self.ZOOM_LEVELS])
        combo.set(self.format_zoom(1))
        combo.pack(side='left')
        combo.bind('<<ComboboxSelected>>', lambda e: self.on_zoom_entered(key))
        combo.bind('<Return>', lambda e: self.on_zoom_entered(key))
        combo.bind('<FocusOut>', lambda e: self.on_zoom_entered(key))

        zoom_out = ttk.Button(header, text='－', width=3, command=lambda: self.step_zoom(key, -1))
        zoom_out.pack(side='left', padx=(4, 0))
        zoom_in = ttk.Button(header, text='＋', width=3, command=lambda: self.step_zoom(key, 1))
        zoom_in.pack(side='left', padx=(2, 0))

        # 範囲指定（ONの間は左ドラッグで範囲を描く）と解除
        self.select_vars[key] = tk.BooleanVar(value=False)
        select = ttk.Checkbutton(header, variable=self.select_vars[key],
                                 command=lambda: self.on_select_mode(key))
        select.pack(side='left', padx=(12, 0))
        clear = ttk.Button(header, state='disabled', command=lambda: self.clear_area(key))
        clear.pack(side='left', padx=(2, 0))

        widgets = {'title': title, 'combo': combo, 'select': select, 'clear': clear}
        if key == 'main':
            # 操作説明（控えめに表示）
            widgets['rotation_label'] = ttk.Label(header)
            widgets['rotation_label'].pack(side='left', padx=(12, 2))

            # 入力は0.01度単位、▲▼は0.1度ずつ
            self.rotation_spin = ttk.Spinbox(
                header, from_=-180, to=180, increment=0.1, format='%.2f', width=8,
                wrap=True, command=self.on_rotation_entered)
            self.rotation_spin.set('0.00')
            self.rotation_spin.pack(side='left')
            self.rotation_spin.bind('<Return>', self.on_rotation_entered)
            self.rotation_spin.bind('<FocusOut>', self.on_rotation_entered)
            ttk.Label(header, text='°').pack(side='left', padx=(2, 0))

            widgets['hint'] = ttk.Label(header, foreground='#777777')
            widgets['hint'].pack(side='left', padx=(12, 2))

        self.zoom_widgets[key] = widgets
        return header

    def setup_events(self):
        """イベントハンドラーを設定"""
        # ドラッグ&ドロップ
        self.main_canvas.drop_target_register(tkdnd.DND_FILES)
        self.main_canvas.dnd_bind('<<Drop>>', self.on_drop)

        # クリップボードから貼り付け
        self.root.bind('<Control-v>', self.paste_from_clipboard)
        self.root.bind('<Control-V>', self.paste_from_clipboard)

        # 上側：クリック・ドラッグで対称軸を移動、右（中）ドラッグで表示位置移動
        self.main_canvas.bind('<Button-1>', self.on_canvas_click)
        self.main_canvas.bind('<B1-Motion>', self.on_axis_drag)
        self.main_canvas.bind('<ButtonRelease-1>', self.on_axis_release)
        for button in (2, 3):
            self.main_canvas.bind(f'<ButtonPress-{button}>', lambda e: self.start_pan('main', e))
            self.main_canvas.bind(f'<B{button}-Motion>', lambda e: self.do_pan('main', e))
            self.main_canvas.bind(f'<ButtonRelease-{button}>', lambda e: self.end_pan('main', e))

        # ウィンドウリサイズ
        self.main_canvas.bind('<Configure>', self.on_canvas_configure)

        # プレビュー：クリックで拡大、右クリックで縮小、左（中）ドラッグで表示位置移動
        for side in ('left', 'right'):
            canvas = self.canvases[side]
            canvas.bind('<ButtonPress-1>', lambda e, s=side: self.on_preview_press(s, e))
            canvas.bind('<B1-Motion>', lambda e, s=side: self.on_preview_drag(s, e))
            canvas.bind('<ButtonRelease-1>', lambda e, s=side: self.on_preview_release(s, e))
            canvas.bind('<ButtonPress-2>', lambda e, s=side: self.start_pan(s, e))
            canvas.bind('<B2-Motion>', lambda e, s=side: self.do_pan(s, e))
            canvas.bind('<ButtonRelease-2>', lambda e, s=side: self.end_pan(s, e))
            canvas.bind('<Button-3>', lambda e, s=side: self.step_zoom(s, -1))
            canvas.bind('<Configure>', lambda e, s=side: self.on_preview_configure(s))

        # マウスホイールで拡大縮小（「スクロールで拡大」がONの時）
        self.root.bind_all('<MouseWheel>', self.on_mouse_wheel)

        # 画像をクリックしたら入力欄からフォーカスを外す（入力中の値を確定する）
        self.root.bind_all('<ButtonPress>', self.on_any_button_press)

        # Escで範囲指定をやめる
        self.root.bind('<Escape>', self.cancel_select)

        # ウィンドウ閉じる
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    # ------------------------------------------------------------------
    # 画像がない時の表示
    # ------------------------------------------------------------------

    def show_instruction_text(self):
        """画像がない時の案内（ドロップ領域）をキャンバス上に表示"""
        canvas = self.main_canvas
        canvas.delete("instruction")
        if self.original_image is not None:
            return

        canvas_width = canvas.winfo_width()
        canvas_height = canvas.winfo_height()
        if canvas_width <= 1 or canvas_height <= 1:
            return

        tm = self.translation_manager
        wrap = max(120, canvas_width - 100)  # 枠からはみ出さないよう折り返す

        title = canvas.create_text(
            0, 0, anchor='n', text=tm.get_text('instruction_title'),
            font=(UI_FONT, 15, 'bold'), fill='#34507a', width=wrap, justify='center',
            tags="instruction")
        body = canvas.create_text(
            0, 0, anchor='n', text=tm.get_text('instruction_text'),
            font=(UI_FONT, 10), fill='#5b6675', width=wrap, justify='center',
            tags="instruction")

        # テキストの実際の大きさに合わせて上下中央に配置
        _, ty1, _, ty2 = canvas.bbox(title)
        _, by1, _, by2 = canvas.bbox(body)
        gap = 10
        total = (ty2 - ty1) + gap + (by2 - by1)
        top = (canvas_height - total) / 2
        canvas.coords(title, canvas_width / 2, top)
        canvas.coords(body, canvas_width / 2, top + (ty2 - ty1) + gap)

        # テキストを囲む破線の枠（キャンバスからはみ出さないように制限）
        x1, y1, x2, y2 = canvas.bbox("instruction")
        pad_x, pad_y = 36, 24
        rect = canvas.create_rectangle(
            max(8, x1 - pad_x), max(8, y1 - pad_y),
            min(canvas_width - 8, x2 + pad_x), min(canvas_height - 8, y2 + pad_y),
            fill='#f8f9fb', outline='#8ea3c2', width=2, dash=(6, 4),
            tags="instruction")
        canvas.tag_lower(rect)

    def draw_placeholder(self, canvas):
        """プレビューの「画像が選択されていません」表示"""
        canvas.delete("all")
        canvas.create_text(
            canvas.winfo_width() // 2,
            canvas.winfo_height() // 2,
            text=self.translation_manager.get_text('no_image_text'),
            fill='#7a808a',
            font=(UI_FONT, 10)
        )

    def initialize_preview_areas(self):
        """プレビューエリアの初期表示"""
        # キャンバスのサイズが確定していない場合は再試行
        if (self.left_canvas.winfo_width() <= 1 or
            self.right_canvas.winfo_width() <= 1):
            self.root.after(200, self.initialize_preview_areas)
            return

        if self.original_image is None:
            self.draw_placeholder(self.left_canvas)
            self.draw_placeholder(self.right_canvas)

    # ------------------------------------------------------------------
    # 言語
    # ------------------------------------------------------------------

    def on_language_change(self, event=None):
        """言語変更イベント"""
        language = self.ui_elements['language_combo'].get()
        self.translation_manager.set_language(language)
        self.config_manager.set_language(language)
        self.update_ui_text()

        # 指示テキストも更新
        if self.original_image is None:
            self.show_instruction_text()
            self.initialize_preview_areas()

    def update_ui_text(self):
        """UI要素のテキストを更新"""
        tm = self.translation_manager

        self.root.title(tm.get_text('window_title'))
        self.ui_elements['language_label'].config(text=tm.get_text('language_label'))
        self.ui_elements['open_btn'].config(text=tm.get_text('open_file_button'))
        self.ui_elements['paste_btn'].config(text=tm.get_text('paste_button'))
        self.ui_elements['scroll_zoom_check'].config(text=tm.get_text('scroll_zoom_label'))

        self.zoom_widgets['main']['title'].config(text=tm.get_text('main_view_label'))
        self.zoom_widgets['main']['rotation_label'].config(text=tm.get_text('rotation_label'))
        self.update_hint()
        for key in self.VIEW_KEYS:
            self.zoom_widgets[key]['select'].config(text=tm.get_text('select_area'))
            self.zoom_widgets[key]['clear'].config(text=tm.get_text('clear_area'))
        for side in ('left', 'right'):
            self.zoom_widgets[side]['title'].config(text=tm.get_text(f'{side}_based_label'))
            self.ui_elements[f'{side}_save_btn'].config(text=tm.get_text('save_button'))
            self.ui_elements[f'{side}_copy_btn'].config(text=tm.get_text('copy_button'))

    # ------------------------------------------------------------------
    # 画像の読み込み
    # ------------------------------------------------------------------

    def on_drop(self, event):
        """ファイルドロップ処理"""
        try:
            # ファイルパスの解析（複数ファイルや特殊文字に対応）
            files = []
            data = event.data

            # 複数ファイルの場合の処理
            if data.startswith('{') and data.endswith('}'):
                # 中括弧で囲まれている場合（複数ファイルまたは特殊文字）
                data = data[1:-1]  # 中括弧を除去
                files = [data]  # 1つのファイルとして扱う
            else:
                # スペース区切りの場合
                files = data.split()

            if files:
                # 最初のファイルのみを処理
                file_path = files[0].strip('{}').strip('"').strip("'")
                self.load_image(file_path)

        except Exception as e:
            self.show_error('load_error', e)

    def select_file(self):
        """ファイル選択ダイアログ"""
        tm = self.translation_manager
        file_path = filedialog.askopenfilename(
            title=tm.get_text('open_image'),
            filetypes=tm.get_text('file_types')
        )

        if file_path:
            self.load_image(file_path)

    def paste_from_clipboard(self, event=None):
        """クリップボードの画像（またはコピーされた画像ファイル）を読み込み"""
        # 入力欄でのCtrl+Vは通常の文字の貼り付けとして扱う
        if event is not None and isinstance(event.widget, (tk.Entry, ttk.Entry)):
            return

        try:
            data = ImageGrab.grabclipboard()
        except Exception as e:
            self.show_error('load_error', e)
            return

        if isinstance(data, Image.Image):
            self.set_image(data)
        elif isinstance(data, list) and data:
            self.load_image(data[0])
        else:
            tm = self.translation_manager
            messagebox.showinfo(tm.get_text('info_title'), tm.get_text('no_clipboard_image'))

    def load_image(self, file_path):
        """画像ファイルを読み込み"""
        try:
            # 対応形式チェック
            valid_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.tif', '.webp']
            if not any(file_path.lower().endswith(ext) for ext in valid_extensions):
                tm = self.translation_manager
                messagebox.showerror(tm.get_text('error_title'), tm.get_text('invalid_file'))
                return

            self.set_image(Image.open(file_path))

        except Exception as e:
            self.show_error('load_error', e)

    def set_image(self, image):
        """読み込んだ画像を表示対象に設定"""
        # RGB変換（透明度がある場合の対応）
        if image.mode != 'RGB':
            image = image.convert('RGB')
        image.load()

        self.original_image = image
        self.image_size = image.size
        self.reduced_cache = {}
        self.source_cache = {}
        self.rotation = 0.0
        self.rotation_spin.set('0.00')
        self.cancel_rotation_timer()
        self.axis_ratio = 0.5
        self.reset_views()
        self.region = None
        self.output_regions = {'left': None, 'right': None}
        self.selecting = None
        for var in self.select_vars.values():
            var.set(False)
        self.update_area_controls()

        for canvas in self.canvases.values():
            canvas.delete("all")
        self.schedule_render(*self.VIEW_KEYS)

    def show_error(self, key, error):
        tm = self.translation_manager
        messagebox.showerror(tm.get_text('error_title'), tm.get_text(key).format(str(error)))

    # ------------------------------------------------------------------
    # 描画
    # ------------------------------------------------------------------

    def schedule_render(self, *keys):
        """再描画を予約（アイドル時にまとめて1回だけ実行して即時反映）"""
        self.pending_views.update(keys)
        if self.render_timer is None:
            self.render_timer = self.root.after_idle(self._run_render)

    def _run_render(self):
        self.render_timer = None
        keys, self.pending_views = self.pending_views, set()
        if self.original_image is None:
            return
        draft = self.rotation_timer is not None  # 回転の操作中は軽い画像で描画
        for key in self.VIEW_KEYS:
            if key in keys:
                self.render_view(key, draft=draft)
        self.update_zoom_controls()

    def schedule_preview_update(self):
        """下側のプレビューを更新"""
        self.schedule_render('left', 'right')

    def get_scaled_source(self, scale, draft=False):
        """表示倍率に足りる解像度の画像を取得。draftなら画素数を抑えて高速に描けるものを選ぶ"""
        orig = self.original_image
        pixels = orig.width * orig.height
        level = 0
        while ((scale * 2 ** (level + 1) <= 1 or (draft and pixels / 4 ** level > self.DRAFT_PIXELS))
               and min(orig.size) / 2 ** (level + 1) >= 8):
            level += 1
        return self.get_source(level)

    def get_source(self, level=0):
        """回転を反映した画像を取得（level: 1/2縮小の段数。縮小画像も回転画像もキャッシュ）"""
        if level not in self.source_cache:
            if level not in self.reduced_cache:
                orig = self.original_image
                self.reduced_cache[level] = orig.reduce(2 ** level) if level else orig
            self.source_cache[level] = rotate_image(self.reduced_cache[level], self.rotation)
        return self.source_cache[level]

    def get_view_size(self, key):
        """表示対象画像（元画像またはフル解像度の対称画像）のサイズ"""
        width, height = self.image_size
        if key == 'main' or self.get_region() is not None:
            return width, height  # 範囲だけ対称にするときは元画像と同じサイズ
        half = self.original_axis if key == 'left' else width - self.original_axis
        return half * 2, height

    def get_view_geometry(self, key):
        """表示倍率・表示範囲（対象画像上の座標）・出力サイズ・表示位置を計算"""
        canvas = self.canvases[key]
        canvas_width, canvas_height = canvas.winfo_width(), canvas.winfo_height()
        if canvas_width <= 1 or canvas_height <= 1:
            return None

        width, height = self.get_view_size(key)
        view = self.views[key]
        if key == 'main':
            # 元画像は小さい画像でも枠に合わせて表示
            fit = min((canvas_width - 20) / width, (canvas_height - 20) / height)
        else:
            fit = min((canvas_width - 10) / width, (canvas_height - 10) / height, 1.0)
        scale = fit * view['zoom']

        x0, x1, out_w, ox = self._view_range(width, canvas_width, scale, view, 'cx')
        y0, y1, out_h, oy = self._view_range(height, canvas_height, scale, view, 'cy')
        return scale, (x0, y0, x1, y1), (out_w, out_h), (ox, oy)

    def _view_range(self, size, canvas_size, scale, view, key):
        """1軸分の表示範囲を計算。view[key]はキャンバス中央に来る画像上の位置（0〜1）で、
        画像の端がキャンバス中央に来るところまで自由に移動できる"""
        view[key] = min(max(view[key], 0.0), 1.0)
        # キャンバス左端（上端）に当たる画像上の座標
        start = view[key] * size - canvas_size / (2 * scale)
        # 画像が表示される範囲をキャンバスのピクセル単位で求め、画像上の範囲に戻す
        offset = min(max(0, round(-start * scale)), canvas_size - 1)
        end = max(offset + 1, min(canvas_size, round((size - start) * scale)))
        # 画像の端が見えている側は端まで含める（丸めで端が欠けないように）
        x0 = 0.0 if offset > 0 else max(0.0, start + offset / scale)
        x1 = float(size) if end < canvas_size else min(float(size), start + end / scale)
        return x0, max(x1, x0 + 1e-3), end - offset, offset

    def view_segments(self, key, source):
        """表示対象画像を元画像（source）から組み立てる手順。
        (表示対象画像の幅, [(x範囲, y範囲, 元画像x座標への変換定数, 反転するか), ...]) を返す。
        反転しない部分は x + 定数、反転する部分は 定数 - x が元画像のx座標。後のものほど上に貼る"""
        width, height = source.size
        rows = (0, height)
        if key == 'main':
            return width, [((0, width), rows, 0, False)]

        axis = max(1, min(width - 1, round(self.original_axis * width / self.image_size[0])))
        region = self.get_region(width, height)
        if region is not None:
            # 範囲内だけ対称軸で反転コピーし、範囲外は元のまま
            rx0, ry0, rx1, ry1 = region
            if key == 'left':
                m0, m1 = max(rx0, axis), min(rx1, 2 * axis)
            else:
                m0, m1 = max(rx0, 2 * axis - width), min(rx1, axis)
            return width, [((0, width), rows, 0, False), ((m0, m1), (ry0, ry1), 2 * axis - 1, True)]

        half = axis if key == 'left' else width - axis
        total = 2 * half
        if key == 'left':
            return total, [((0, half), rows, 0, False), ((half, total), rows, total - 1, True)]
        return total, [((0, half), rows, axis + half - 1, True), ((half, total), rows, axis - half, False)]

    def compose_view(self, key, source, box):
        """表示対象画像（元画像・対称画像）の整数範囲 box を元画像（source）から組み立てる"""
        ix0, iy0, ix1, iy1 = box
        image = Image.new('RGB', (ix1 - ix0, iy1 - iy0), color='white')
        for (s0, s1), (r0, r1), c, mirrored in self.view_segments(key, source)[1]:
            a, b = max(ix0, s0), min(ix1, s1)
            ya, yb = max(iy0, r0), min(iy1, r1)
            if a >= b or ya >= yb:
                continue
            if mirrored:
                part = ImageOps.mirror(source.crop((c - b + 1, ya, c - a + 1, yb)))
            else:
                part = source.crop((a + c, ya, b + c, yb))
            image.paste(part, (a - ix0, ya - iy0))
        return image

    def render_region(self, key, source, box, out_size, pixel_scale, resample):
        """表示範囲だけを元画像から直接組み立てて描画サイズに変換（対称画像は反転して貼り合わせ）"""
        total, height = self.view_segments(key, source)[0], source.height

        bx0, by0, bx1, by1 = box
        bx1, by1 = min(bx1, total), min(by1, height)
        bx0, by0 = min(bx0, bx1 - 1e-3), min(by0, by1 - 1e-3)

        # 縮小フィルタは範囲外の近傍画素も参照するので、その分だけ余白を付けて切り出す
        support = {Image.Resampling.NEAREST: 0, Image.Resampling.BILINEAR: 1}.get(resample, 3)
        pad = math.ceil(support / min(pixel_scale, 1)) + 1 if support else 0
        ix0, iy0 = max(0, int(bx0) - pad), max(0, int(by0) - pad)
        ix1 = max(ix0 + 1, min(total, math.ceil(bx1) + pad))
        iy1 = max(iy0 + 1, min(height, math.ceil(by1) + pad))

        region = self.compose_view(key, source, (ix0, iy0, ix1, iy1))
        return region.resize(out_size, resample,
                             box=(bx0 - ix0, by0 - iy0, bx1 - ix0, by1 - iy0))

    def render_view(self, key, fast=False, draft=False):
        """指定の表示（上側/左右プレビュー）を現在の倍率・表示位置で描画"""
        canvas = self.canvases[key]
        geometry = self.get_view_geometry(key)
        if geometry is None:
            return
        scale, box, out_size, (x, y) = geometry

        try:
            source = self.get_scaled_source(scale, draft)
            kx = source.width / self.image_size[0]
            ky = source.height / self.image_size[1]
            box_in_source = (box[0] * kx, box[1] * ky, box[2] * kx, box[3] * ky)
            # 上側は画質優先（移動中のみ高速）、プレビューは速度優先
            if key == 'main' and not fast and not draft:
                resample = Image.Resampling.LANCZOS
            else:
                resample = Image.Resampling.BILINEAR
            # 大きく拡大するときはドットがわかるようにNEAREST
            if scale / ky >= 2 and not draft:
                resample = Image.Resampling.NEAREST
            photo = ImageTk.PhotoImage(
                self.render_region(key, source, box_in_source, out_size, scale / ky, resample))
            self.photos[key] = photo

            # キャンバスに表示（既存の画像アイテムがあれば差し替えのみ）
            items = canvas.find_withtag("view_image")
            if items:
                canvas.itemconfigure(items[0], image=photo)
                canvas.coords(items[0], x, y)
            else:
                canvas.delete("all")
                canvas.create_image(x, y, anchor='nw', image=photo, tags="view_image")

            if key == 'main':
                self.main_geometry = geometry
                self.image_bounds = (x, y, x + out_size[0], y + out_size[1])
            self.draw_area(key, geometry)
            if key == 'main':
                self.draw_symmetry_axis()
            self.update_cursor(key)

        except Exception as e:
            print(f"Error displaying view: {e}")
            # エラーが発生した場合はメッセージを表示
            canvas.delete("all")
            canvas.create_text(
                canvas.winfo_width() // 2,
                canvas.winfo_height() // 2,
                text="Preview error",
                fill='red',
                font=(UI_FONT, 10)
            )

    def create_symmetric_image(self, side):
        """保存・コピー用のフル解像度の対称画像（下側の範囲指定があればその範囲だけ）"""
        source = self.get_source()
        width = self.view_segments(side, source)[0]
        box = self.get_output_box(side) or (0, 0, width, source.height)
        x0, y0, x1, y1 = (round(v) for v in box)
        return self.compose_view(side, source, (x0, y0, max(x1, x0 + 1), max(y1, y0 + 1)))

    # ------------------------------------------------------------------
    # 対称軸（上側）
    # ------------------------------------------------------------------

    def draw_symmetry_axis(self):
        """対称軸を描画"""
        self.main_canvas.delete("symmetry_axis")
        if self.main_geometry is None or self.image_bounds is None:
            return

        scale, (x0, _, x1, _), _, (ox, _) = self.main_geometry
        axis = self.axis_ratio * self.image_size[0]
        if not x0 <= axis <= x1:
            return  # 拡大中で軸が表示範囲外
        axis_x = ox + (axis - x0) * scale

        _, y1, _, y2 = self.image_bounds

        # 赤い縦線を描画（画像の範囲内のみ）
        self.main_canvas.create_line(
            axis_x, y1, axis_x, y2,
            fill='red',
            width=3,
            tags="symmetry_axis"
        )

        # ドラッグ可能な範囲を示すハンドル
        handle_y = (y1 + y2) // 2
        self.main_canvas.create_oval(
            axis_x - 6, handle_y - 6,
            axis_x + 6, handle_y + 6,
            fill='red',
            outline='darkred',
            width=2,
            tags="symmetry_axis"
        )

    def is_point_in_image(self, x, y):
        """指定した点が画像内にあるかチェック"""
        if self.image_bounds is None:
            return False

        x1, y1, x2, y2 = self.image_bounds
        return x1 <= x <= x2 and y1 <= y <= y2

    def move_axis_to(self, canvas_x):
        """上側キャンバスのx座標に対称軸を移動（表示中の範囲内に制限）"""
        scale, (x0, _, x1, _), _, (ox, _) = self.main_geometry
        axis = min(max(x0 + (canvas_x - ox) / scale, x0), x1)
        ratio = axis / self.image_size[0]
        if ratio != self.axis_ratio:
            self.axis_ratio = ratio
            self.draw_symmetry_axis()
            self.schedule_preview_update()

    def on_canvas_click(self, event):
        """上側キャンバスのクリック：画像内なら対称軸を移動してドラッグ開始"""
        if self.original_image is None or self.main_geometry is None:
            return
        if self.wants_select('main', event):
            self.start_select('main', event)
            return
        if not self.is_point_in_image(event.x, event.y):
            return

        self.move_axis_to(event.x)
        self.is_dragging = True

    def on_axis_drag(self, event):
        """対称軸ドラッグ処理"""
        if self.selecting is not None:
            self.update_select(event)
        elif self.is_dragging:
            self.move_axis_to(event.x)

    def on_axis_release(self, event):
        """対称軸ドラッグ終了"""
        self.is_dragging = False
        if self.selecting is not None:
            self.finish_select(event)

    # ------------------------------------------------------------------
    # 回転
    # ------------------------------------------------------------------

    def on_rotation_entered(self, event=None):
        """回転欄で入力された角度（0.01度単位）や▲▼の操作を反映"""
        try:
            angle = float(self.rotation_spin.get().strip().replace('°', ''))
            if not math.isfinite(angle):
                angle = self.rotation
        except ValueError:
            angle = self.rotation

        if abs(angle) > 180:
            angle = (angle + 180) % 360 - 180
        angle = round(angle, 2) + 0.0  # -0.0を0.0にする

        if self.original_image is None:
            self.rotation_spin.set('0.00')
            return
        self.rotation_spin.set(f"{angle:.2f}")
        if angle != self.rotation:
            self.set_rotation(angle)

    def set_rotation(self, angle):
        """回転角度を設定（対称軸と表示中心は画像上の同じ位置を保つ）"""
        old_width = self.image_size[0]
        old_sizes = {key: self.get_view_size(key) for key in self.VIEW_KEYS}

        old_size = self.image_size
        self.rotation = angle
        self.source_cache = {}
        self.image_size = rotated_size(*self.original_image.size, angle)

        # 範囲も画像の中心からの位置を保つ（下側の範囲のxは対称軸からの距離なのでyだけ）
        dx = (self.image_size[0] - old_size[0]) / 2
        dy = (self.image_size[1] - old_size[1]) / 2
        if self.region is not None:
            x0, y0, x1, y1 = self.region
            self.region = (x0 + dx, y0 + dy, x1 + dx, y1 + dy)
        for side, area in self.output_regions.items():
            if area is not None:
                x0, y0, x1, y1 = area
                self.output_regions[side] = (x0, y0 + dy, x1, y1 + dy)

        # 回転は画像の中心が基準なので、中心からの距離を保つように相対位置を換算
        ratio = 0.5 + (self.axis_ratio - 0.5) * old_width / self.image_size[0]
        self.axis_ratio = min(max(ratio, 0.0), 1.0)
        for key, (old_w, old_h) in old_sizes.items():
            width, height = self.get_view_size(key)
            view = self.views[key]
            view['cx'] = 0.5 + (view['cx'] - 0.5) * old_w / width
            view['cy'] = 0.5 + (view['cy'] - 0.5) * old_h / height

        # 操作中は軽い画像で描画し、止まったら高画質で描き直す
        self.cancel_rotation_timer()
        self.rotation_timer = self.root.after(self.ROTATION_SETTLE_MS, self.on_rotation_settled)
        self.schedule_render(*self.VIEW_KEYS)

    def cancel_rotation_timer(self):
        if self.rotation_timer is not None:
            self.root.after_cancel(self.rotation_timer)
            self.rotation_timer = None

    def on_rotation_settled(self):
        self.rotation_timer = None
        self.schedule_render(*self.VIEW_KEYS)

    def on_any_button_press(self, event):
        if event.widget in self.canvases.values():
            event.widget.focus_set()

    # ------------------------------------------------------------------
    # 拡大縮小・表示位置の移動
    # ------------------------------------------------------------------

    def reset_views(self):
        self.views = {key: {'zoom': 1.0, 'cx': 0.5, 'cy': 0.5} for key in self.VIEW_KEYS}

    @staticmethod
    def format_zoom(zoom):
        return f"×{round(zoom, 2):g}"

    def update_zoom_controls(self):
        """倍率コンボボックスの表示を更新（入力中のものは除く）"""
        focus = self.root.focus_get()
        for key in self.VIEW_KEYS:
            combo = self.zoom_widgets[key]['combo']
            if combo is not focus:
                combo.set(self.format_zoom(self.views[key]['zoom']))

    def set_zoom(self, key, zoom, anchor=None):
        """倍率を設定。anchor（キャンバス座標）を指定するとその点の画像位置を固定して拡大縮小"""
        if self.original_image is None:
            return
        zoom = min(max(zoom, 1.0), self.MAX_ZOOM)
        view = self.views[key]

        if zoom <= 1.0:
            # 等倍（全体表示）に戻したら中央に戻す
            view['cx'] = view['cy'] = 0.5
        elif anchor is not None:
            geometry = self.get_view_geometry(key)
            if geometry is not None:
                scale, (x0, y0, _, _), _, (ox, oy) = geometry
                width, height = self.get_view_size(key)
                canvas = self.canvases[key]
                new_scale = scale / view['zoom'] * zoom
                point_x = x0 + (anchor[0] - ox) / scale
                point_y = y0 + (anchor[1] - oy) / scale
                view['cx'] = (point_x + (canvas.winfo_width() / 2 - anchor[0]) / new_scale) / width
                view['cy'] = (point_y + (canvas.winfo_height() / 2 - anchor[1]) / new_scale) / height

        view['zoom'] = zoom
        self.schedule_render(key)

    def next_zoom_level(self, zoom, direction):
        """次（direction>0）または前の倍率段階"""
        if direction > 0:
            return next((z for z in self.ZOOM_LEVELS if z > zoom + 1e-9), self.MAX_ZOOM)
        return next((z for z in reversed(self.ZOOM_LEVELS) if z < zoom - 1e-9), 1)

    def step_zoom(self, key, direction, anchor=None):
        """拡大/縮小ボタン・右クリック・ホイールで1段階拡大縮小"""
        self.set_zoom(key, self.next_zoom_level(self.views[key]['zoom'], direction), anchor)

    def on_zoom_entered(self, key):
        """倍率コンボボックスで選択・入力された倍率を反映（例: ×3, 3, 300%）"""
        combo = self.zoom_widgets[key]['combo']
        text = combo.get().strip().replace('×', '').replace('x', '').replace('X', '')
        try:
            zoom = float(text[:-1]) / 100 if text.endswith('%') else float(text)
        except ValueError:
            zoom = None

        if zoom and zoom > 0 and self.original_image is not None:
            self.set_zoom(key, zoom)
            combo.set(self.format_zoom(self.views[key]['zoom']))
        else:
            combo.set(self.format_zoom(self.views[key]['zoom']))

    def on_mouse_wheel(self, event):
        """マウスホイールでポインタ位置を中心に拡大縮小"""
        if not self.scroll_zoom_var.get() or self.original_image is None:
            return
        widget = self.root.winfo_containing(event.x_root, event.y_root)
        key = next((k for k, c in self.canvases.items() if c is widget), None)
        if key is None:
            return
        anchor = (event.x_root - widget.winfo_rootx(), event.y_root - widget.winfo_rooty())
        self.step_zoom(key, 1 if event.delta > 0 else -1, anchor)

    def start_pan(self, key, event):
        """ボタン押下（プレビューではクリックかドラッグかは離した時に判定）"""
        self.pan = {'key': key, 'x': event.x, 'y': event.y,
                    'start_x': event.x, 'start_y': event.y, 'moved': False}

    def do_pan(self, key, event):
        """ドラッグで表示位置を移動"""
        pan = self.pan
        if pan is None or pan['key'] != key or self.original_image is None:
            return
        if not pan['moved']:
            if abs(event.x - pan['start_x']) + abs(event.y - pan['start_y']) < 4:
                return
            pan['moved'] = True
            self.canvases[key].config(cursor='fleur')

        geometry = self.get_view_geometry(key)
        if geometry is None:
            return
        scale = geometry[0]
        width, height = self.get_view_size(key)
        view = self.views[key]
        view['cx'] -= (event.x - pan['x']) / (scale * width)
        view['cy'] -= (event.y - pan['y']) / (scale * height)
        pan['x'], pan['y'] = event.x, event.y
        self.render_view(key, fast=True)

    def end_pan(self, key, event):
        """ドラッグ終了。ドラッグ情報を返す"""
        pan, self.pan = self.pan, None
        if pan is not None and pan['moved']:
            self.update_cursor(key)
            if key == 'main':
                self.schedule_render('main')  # 移動中は高速描画だったので高画質で描き直す
        return pan

    def on_preview_press(self, side, event):
        """プレビューの左ボタン押下：範囲指定中なら範囲を描き始め、それ以外は表示位置の移動"""
        if self.wants_select(side, event):
            self.start_select(side, event)
        else:
            self.start_pan(side, event)

    def on_preview_drag(self, side, event):
        if self.selecting is not None:
            self.update_select(event)
        else:
            self.do_pan(side, event)

    def on_preview_release(self, side, event):
        """プレビューのクリック（ドラッグなし）ならクリック位置を中心に拡大"""
        if self.selecting is not None:
            self.finish_select(event)
            return
        pan = self.end_pan(side, event)
        if pan is None or pan['moved'] or self.original_image is None:
            return
        geometry = self.get_view_geometry(side)
        if geometry is None:
            return
        scale, (x0, y0, _, _), _, (ox, oy) = geometry
        width, height = self.get_view_size(side)

        view = self.views[side]
        point_x = min(max(x0 + (event.x - ox) / scale, 0), width)
        point_y = min(max(y0 + (event.y - oy) / scale, 0), height)
        view['cx'], view['cy'] = point_x / width, point_y / height
        self.set_zoom(side, view['zoom'] * 2)

    # ------------------------------------------------------------------
    # 範囲指定
    # ------------------------------------------------------------------

    def get_region(self, width=None, height=None):
        """上側の範囲（対称にする範囲）を、幅width・高さheightの画像上の整数座標で返す。
        省略時は回転後の画像サイズ。範囲がなければNone"""
        if self.region is None:
            return None
        full_w, full_h = self.image_size
        width = full_w if width is None else width
        height = full_h if height is None else height
        x0, y0, x1, y1 = self.region
        kx, ky = width / full_w, height / full_h
        x0, x1 = (min(max(round(v * kx), 0), width) for v in (x0, x1))
        y0, y1 = (min(max(round(v * ky), 0), height) for v in (y0, y1))
        if x1 - x0 < 1 or y1 - y0 < 1:
            return None
        return x0, y0, x1, y1

    def axis_in_view(self, key):
        """表示対象画像（フル解像度）上の対称軸のx座標"""
        if key == 'main' or self.get_region() is not None:
            return self.original_axis
        return self.get_view_size(key)[0] / 2

    def get_output_box(self, side):
        """下側の範囲（保存・コピーする範囲）を表示対象画像上の座標で返す。なければNone"""
        area = self.output_regions[side]
        if area is None:
            return None
        width, height = self.get_view_size(side)
        axis = self.axis_in_view(side)
        x0, x1 = (min(max(v + axis, 0), width) for v in (area[0], area[2]))
        y0, y1 = (min(max(v, 0), height) for v in (area[1], area[3]))
        if x1 - x0 < 1 or y1 - y0 < 1:
            return None
        return x0, y0, x1, y1

    def get_area_box(self, key):
        """表示中の範囲（ドラッグ中ならその範囲）を表示対象画像上の座標で返す"""
        sel = self.selecting
        if sel is not None and sel['key'] == key:
            return self.get_area_box_of(sel)
        if key == 'main':
            return self.get_region()
        return self.get_output_box(key)

    def draw_area(self, key, geometry):
        """範囲の枠を描画（上側は青、下側はオレンジの破線）"""
        canvas = self.canvases[key]
        canvas.delete("area")
        box = self.get_area_box(key)
        if box is None or geometry is None:
            return
        scale, (vx0, vy0, _, _), _, (ox, oy) = geometry
        x0, y0 = ox + (box[0] - vx0) * scale, oy + (box[1] - vy0) * scale
        x1, y1 = ox + (box[2] - vx0) * scale, oy + (box[3] - vy0) * scale
        color = '#1565d8' if key == 'main' else '#e67e00'
        canvas.create_rectangle(x0, y0, x1, y1, outline='white', width=3, tags="area")
        canvas.create_rectangle(x0, y0, x1, y1, outline=color, width=2, dash=(6, 4), tags="area")

    def wants_select(self, key, event):
        """左ボタン押下で範囲を描くか（「範囲指定」がON、またはShiftを押しながら）"""
        if self.original_image is None:
            return False
        return self.select_vars[key].get() or bool(event.state & 0x0001)

    def event_to_view(self, key, event):
        """キャンバス座標を表示対象画像上の座標に変換（画像の範囲内に制限）"""
        geometry = self.get_view_geometry(key)
        if geometry is None:
            return None
        scale, (vx0, vy0, _, _), _, (ox, oy) = geometry
        width, height = self.get_view_size(key)
        x = min(max(vx0 + (event.x - ox) / scale, 0), width)
        y = min(max(vy0 + (event.y - oy) / scale, 0), height)
        return x, y

    def start_select(self, key, event):
        point = self.event_to_view(key, event)
        if point is None:
            return
        self.selecting = {'key': key, 'start': point, 'end': point}
        self.draw_area(key, self.get_view_geometry(key))

    def update_select(self, event):
        sel = self.selecting
        point = self.event_to_view(sel['key'], event)
        if point is not None:
            sel['end'] = point
        self.draw_area(sel['key'], self.get_view_geometry(sel['key']))
        if sel['key'] == 'main':
            self.main_canvas.tag_raise("symmetry_axis")

    def finish_select(self, event):
        """範囲を確定（ほとんど動かしていなければ何もしない）"""
        self.update_select(event)
        sel, self.selecting = self.selecting, None
        key = sel['key']
        x0, y0, x1, y1 = self.get_area_box_of(sel)
        geometry = self.get_view_geometry(key)
        if geometry is None or min(x1 - x0, y1 - y0) * geometry[0] < 4:
            self.draw_area(key, geometry)  # 元の範囲の表示に戻す
            return

        if key == 'main':
            self.region = (x0, y0, x1, y1)
            # 下側の画像の大きさが変わるので表示を全体表示に戻す
            for side in ('left', 'right'):
                self.views[side] = {'zoom': 1.0, 'cx': 0.5, 'cy': 0.5}
            self.schedule_render(*self.VIEW_KEYS)
        else:
            axis = self.axis_in_view(key)
            self.output_regions[key] = (x0 - axis, y0, x1 - axis, y1)
            self.schedule_render(key)
        self.select_vars[key].set(False)
        self.update_area_controls()

    @staticmethod
    def get_area_box_of(sel):
        (ax, ay), (bx, by) = sel['start'], sel['end']
        return min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)

    def clear_area(self, key):
        """範囲を解除"""
        if key == 'main':
            if self.region is None:
                return
            self.region = None
            for side in ('left', 'right'):
                self.views[side] = {'zoom': 1.0, 'cx': 0.5, 'cy': 0.5}
            self.schedule_render(*self.VIEW_KEYS)
        else:
            self.output_regions[key] = None
            self.schedule_render(key)
        self.update_area_controls()

    def on_select_mode(self, key):
        """「範囲指定」ボタンのON/OFF"""
        if self.original_image is None:
            self.select_vars[key].set(False)
        self.update_area_controls()

    def cancel_select(self, event=None):
        """Esc：ドラッグ中の範囲指定と「範囲指定」ボタンのONをやめる"""
        sel, self.selecting = self.selecting, None
        for var in self.select_vars.values():
            var.set(False)
        if sel is not None:
            self.draw_area(sel['key'], self.get_view_geometry(sel['key']))
        self.update_area_controls()

    def update_area_controls(self):
        """「範囲解除」ボタンの有効/無効、カーソル、操作説明を現在の状態に合わせる"""
        has_area = {'main': self.region is not None,
                    'left': self.output_regions['left'] is not None,
                    'right': self.output_regions['right'] is not None}
        for key in self.VIEW_KEYS:
            self.zoom_widgets[key]['clear'].config(state='normal' if has_area[key] else 'disabled')
            self.update_cursor(key)
        self.update_hint()

    def update_cursor(self, key):
        canvas = self.canvases[key]
        if self.original_image is None:
            cursor = ''
        elif self.select_vars[key].get():
            cursor = 'crosshair'
        elif self.pan is not None and self.pan['key'] == key and self.pan['moved']:
            cursor = 'fleur'
        else:
            cursor = 'sb_h_double_arrow' if key == 'main' else 'fleur'
        if canvas.cget('cursor') != cursor:
            canvas.config(cursor=cursor)

    def update_hint(self):
        hint = 'area_hint' if self.select_vars['main'].get() else 'axis_hint'
        self.zoom_widgets['main']['hint'].config(text=self.translation_manager.get_text(hint))

    # ------------------------------------------------------------------
    # 保存・コピー
    # ------------------------------------------------------------------

    def get_symmetric_result(self, side):
        """保存・コピー用のフル解像度の対称画像"""
        if self.original_image is None:
            tm = self.translation_manager
            messagebox.showwarning(tm.get_text('warning_title'), tm.get_text('no_image_text'))
            return None
        return self.create_symmetric_image(side)

    def copy_to_clipboard(self, side):
        """対称画像をクリップボードにコピー"""
        image = self.get_symmetric_result(side)
        if image is None:
            return
        try:
            copy_image_to_clipboard(image)
        except Exception as e:
            self.show_error('copy_error', e)
            return

        # ボタンの表示で完了を知らせる（ダイアログは出さない）
        button = self.ui_elements[f'{side}_copy_btn']
        button.config(text=self.translation_manager.get_text('copied_text'))
        self.root.after(1500, lambda: button.config(
            text=self.translation_manager.get_text('copy_button')))

    def save_image(self, side):
        """画像を保存"""
        image = self.get_symmetric_result(side)
        if image is None:
            return
        default_name = "symmetric_left" if side == 'left' else "symmetric_right"

        tm = self.translation_manager
        file_types = [
            ("PNG files", "*.png"),
            ("JPEG files", "*.jpg *.jpeg"),
            ("BMP files", "*.bmp"),
            ("TIFF files", "*.tiff *.tif"),
            ("WebP files", "*.webp"),
            ("All files", "*.*")
        ]

        file_path = filedialog.asksaveasfilename(
            title=tm.get_text('save_image'),
            defaultextension=".png",
            initialfile=default_name,  # initialvalueをinitialfileに変更
            filetypes=file_types
        )

        if file_path:
            try:
                # ファイル拡張子に基づく形式判定
                file_ext = os.path.splitext(file_path)[1].lower()

                if file_ext in ['.jpg', '.jpeg']:
                    # JPEGの場合はRGBに変換
                    rgb_image = image.convert('RGB')
                    rgb_image.save(file_path, 'JPEG', quality=95)
                elif file_ext == '.png':
                    image.save(file_path, 'PNG')
                elif file_ext == '.bmp':
                    image.save(file_path, 'BMP')
                elif file_ext in ['.tiff', '.tif']:
                    image.save(file_path, 'TIFF')
                elif file_ext == '.webp':
                    image.save(file_path, 'WEBP', quality=95)
                else:
                    # デフォルトはPNG
                    image.save(file_path, 'PNG')

                success_msg = tm.get_text('save_success').format(os.path.basename(file_path))
                messagebox.showinfo(tm.get_text('success_title'), success_msg)

            except Exception as e:
                self.show_error('save_error', e)

    # ------------------------------------------------------------------
    # リサイズ・終了
    # ------------------------------------------------------------------

    def on_canvas_configure(self, event):
        """上側キャンバスのリサイズイベント"""
        if self.original_image is not None:
            self.schedule_render('main')
        else:
            # 画像がない場合は指示テキストを更新
            self.show_instruction_text()

    def on_preview_configure(self, side):
        """プレビューキャンバスのリサイズイベント"""
        if self.original_image is not None:
            self.schedule_render(side)
        else:
            self.draw_placeholder(self.canvases[side])

    def on_closing(self):
        """アプリ終了処理"""
        try:
            # ウィンドウ位置とサイズを保存
            geometry = self.root.geometry()
            self.config_manager.set_window_geometry(geometry)

            # 分割位置を保存
            try:
                paned_position = self.main_paned.sashpos(0)
                self.config_manager.set_paned_position(paned_position)
            except:
                pass

            self.config_manager.save_config()

        except Exception as e:
            print(f"Error saving configuration: {e}")

        self.root.destroy()

    def run(self):
        """アプリケーション実行"""
        self.root.mainloop()

if __name__ == "__main__":
    try:
        app = ImageSymmetryApp()
        app.run()
    except Exception as e:
        print(f"Application error: {e}")
        import traceback
        traceback.print_exc()
