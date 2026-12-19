# 画像対称化プレビュー（Image Symmetry Preview）

画像の好きな位置に縦線（対称軸）を引いて、**左半分を反転コピーした画像**と**右半分を反転コピーした画像**をリアルタイムにプレビュー・保存できる Windows 向けのデスクトップツールです。

![スクリーンショット](docs/screenshot.png)

## できること

- 赤い線をドラッグするだけで、左右対称の画像を2パターン同時にプレビュー
- 画像はドラッグ＆ドロップ、ファイル選択、クリップボードからの貼り付け（Ctrl+V）で読み込み
- 傾いた画像は 0.01° 単位で回転してまっすぐに補正
- 範囲を指定して、その中だけを左右対称に（範囲の外は元のまま）。保存・コピーする範囲も指定可能
- 結果をフル解像度で保存（PNG / JPEG / BMP / TIFF / WebP）またはクリップボードにコピー
- 元画像・プレビューそれぞれを拡大して細部を確認（最大 64 倍）
- 日本語 / 英語の切り替え

## 動作環境

- Windows 10 / 11
- Python 3.8 以上（無料。インストール方法は下で説明します）

## はじめかた（初めての方向け）

### 1. Python をインストールする（最初の1回だけ）

1. [python.org のダウンロードページ](https://www.python.org/downloads/) を開き、黄色い「Download Python」ボタンからインストーラーをダウンロードします。
2. インストーラーを起動し、**画面下の「Add python.exe to PATH」に必ずチェックを入れてから**「Install Now」を押します。

> すでに Python が入っている場合はこの手順は不要です。

### 2. このツールをダウンロードする

1. このページ上部の緑色の **「Code」** ボタン →「**Download ZIP**」を押します。
2. ダウンロードした ZIP ファイルを右クリック →「**すべて展開**」で、好きな場所に展開します。

### 3. 起動する

展開したフォルダの中の **`start.bat` をダブルクリック**します。

- **初回だけ**、必要なライブラリを自動でインストールします（黒い画面が表示され、1〜数分かかります。インターネット接続が必要です）。
- 2回目以降は、ダブルクリックするとすぐにアプリが開きます。

> セキュリティの警告が表示された場合は「**実行**」を押してください（「Windows によって PC が保護されました」の画面では「**詳細情報**」→「**実行**」）。インターネットからダウンロードしたファイルを初めて開くときに表示される確認画面です。

## 使い方

1. **画像を読み込む**：上の枠に画像ファイルをドラッグ＆ドロップするか、「画像ファイルを開く」を押すか、コピーした画像を **Ctrl+V** で貼り付けます。
2. **対称軸を決める**：上の画像の **赤い線をドラッグ**（または画像をクリック）して、対称の中心にしたい位置に合わせます。
3. **結果を確認する**：下の「左側基準」（左半分を反転）、「右側基準」（右半分を反転）に結果が表示されます。
4. **保存・コピー**：それぞれの「保存」ボタンでファイルに保存、「クリップボードにコピー」ボタンで他のアプリに貼り付けられます。どちらも元画像と同じ解像度で出力されます。

### 画像の回転

上の枠のタイトル横にある「回転」欄で、元画像を回転できます（プラスが時計回り）。

- **▲▼ボタン**（マウスホイール、キーボードの↑↓でも可）：0.1° ずつ変更
- **直接入力**：0.01° 単位で入力して Enter（例：`1.23`、`-0.05`）。`0` で元の向きに戻ります

回転すると画像全体が収まるように画像サイズが広がり、四隅の余白は白で埋められます。保存・コピーの結果にも回転が反映されます。別の画像を読み込むと回転は 0 に戻ります。

### 範囲指定

各枠のタイトル横にある「範囲指定」にチェックを入れてから画像の上をドラッグすると、範囲を指定できます。範囲を指定すると、チェックは自動で外れます。チェックを入れなくても、**Shift キーを押しながらドラッグ**すれば指定できます。

| 枠 | 範囲指定の効果 |
|---|---|
| 上の枠（元画像）※青い枠 | **範囲の中だけ**を対称軸で反転コピーし、範囲の外は元の画像のまま残します。出力は元画像と同じサイズになります。 |
| 下の枠（プレビュー）※オレンジの枠 | 「保存」「クリップボードにコピー」で**その範囲だけ**を出力します。 |

- 「範囲解除」ボタンで範囲を取り消せます。指定の途中でやめるときは Esc キーを押します。
- 下の枠の範囲は、対称軸からの位置で覚えています。対称軸を動かすと範囲も一緒に動きます。
- 別の画像を読み込むと、範囲はすべて解除されます。

### 拡大・縮小と表示位置の移動

| 操作 | 上の枠（元画像） | 下の枠（プレビュー） |
|---|---|---|
| 倍率を選ぶ | 枠のタイトル横の倍率欄（例：`×2`。`3` や `300%` と直接入力も可） | 同左 |
| 1段階ずつ拡大・縮小 | 倍率欄の横の「＋」「－」ボタン | 同左、または **クリックで拡大 / 右クリックで縮小** |
| マウスホイール | 「スクロールで拡大」にチェックが入っているとき、カーソル位置を中心に拡大・縮小 | 同左 |
| 表示位置の移動 | **右ドラッグ**（ホイールボタンでのドラッグも可） | **ドラッグ**（左ボタン・ホイールボタンどちらでも可） |

表示位置は、倍率に関係なく画像の端が枠の中央に来るところまで自由に動かせます。倍率を「×1」に戻すと中央に戻ります。

拡大しても、対称軸の位置や保存される結果は変わりません。

## 対応している画像形式

| | 形式 |
|---|---|
| 読み込み | JPEG（.jpg .jpeg）、PNG、BMP、GIF、TIFF（.tif .tiff）、WebP |
| 保存 | PNG、JPEG、BMP、TIFF、WebP |

透明部分のある画像は、透明の情報がなくなった状態で読み込まれます（透明だった部分が黒などの色で表示されることがあります）。

## 困ったときは

| 症状 | 対処 |
|---|---|
| 「Python が見つかりません」と表示される | Python をインストールしてください。インストール済みの場合は「Add python.exe to PATH」にチェックを入れずにインストールした可能性があります。インストーラーを再度実行し「Modify」から設定するか、アンインストールしてチェックを入れて入れ直してください。 |
| セットアップに失敗する | インターネット接続を確認してから、もう一度 `start.bat` を実行してください。 |
| 起動しなくなった・動作がおかしい | フォルダ内の `.venv` フォルダを削除してから `start.bat` を実行すると、セットアップをやり直します。 |
| ウィンドウの位置や大きさを初期状態に戻したい | フォルダ内の `config.ini` を削除してください。 |

## コマンドで起動する（Python に慣れている方向け）

```bash
pip install -r requirements.txt
python hiraki.py
```

macOS / Linux でも起動できる見込みですが、動作確認は Windows のみです。「クリップボードにコピー」は Windows でのみ使えます。

## 更新履歴

[CHANGELOG.md](CHANGELOG.md) をご覧ください。

## ライセンス

[MIT License](LICENSE)

---

## English

A small Windows desktop tool that mirrors an image around a vertical axis you drag, and previews both results (left half mirrored / right half mirrored) in real time.

- **Run:** install [Python 3.8+](https://www.python.org/downloads/) (check "Add python.exe to PATH"), download this repository as ZIP, extract it, and double-click `start.bat`. The first launch installs the dependencies automatically.
- **Load:** drag & drop, "Open Image File", or paste with Ctrl+V.
- **Use:** drag the red line to set the axis. Save (PNG/JPEG/BMP/TIFF/WebP) or copy the full-resolution result to the clipboard.
- **Rotate:** use the "Rotate" box above the original image. The ▲▼ buttons change the angle by 0.1°, and you can type values in 0.01° steps (positive is clockwise). The image grows to fit, and the corners are filled with white.
- **Areas:** check "Select area" (or hold Shift) and drag. In the original view, only the area is mirrored and the rest stays as it is. In a preview, Save and Copy output only the area. "Clear area" removes it.
- **Zoom:** zoom box / ＋－ buttons / mouse wheel (when "Scroll to zoom" is checked). In the previews, click to zoom in, right-click to zoom out, and drag (left or middle button) to pan. In the original view, right-drag (or middle-drag) to pan.
- Switch the UI language to English with the language box at the top right.
- Changelog (Japanese): [CHANGELOG.md](CHANGELOG.md)
