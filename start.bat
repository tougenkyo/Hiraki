@echo off
chcp 65001 >nul
cd /d "%~dp0"

rem セットアップ済みならそのまま起動
if exist ".venv\Scripts\pythonw.exe" goto run

echo ==================================================
echo  初回セットアップ中です（数分かかる場合があります）
echo ==================================================
echo.

rem Python を探す（py ランチャー → python の順）
set "PY="
py -3 --version >nul 2>&1
if not errorlevel 1 set "PY=py -3"
if defined PY goto found
python --version >nul 2>&1
if not errorlevel 1 set "PY=python"
if defined PY goto found

echo [エラー] Python が見つかりません。
echo.
echo  1. https://www.python.org/downloads/ から Python をインストールしてください。
echo  2. インストール画面の「Add python.exe to PATH」に必ずチェックを入れてください。
echo  3. インストール後、もう一度 start.bat をダブルクリックしてください。
echo.
pause
exit /b 1

:found
rem このフォルダ専用の環境(.venv)を作り、必要なライブラリを入れる
%PY% -m venv .venv
if errorlevel 1 goto setup_error
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto setup_error
echo.
echo セットアップが完了しました。アプリを起動します。

:run
start "" ".venv\Scripts\pythonw.exe" "%~dp0hiraki.py"
exit /b 0

:setup_error
echo.
echo [エラー] セットアップに失敗しました。上に表示されたメッセージを確認してください。
echo インターネットに接続されているか確認し、もう一度 start.bat を実行してください。
if exist ".venv" rmdir /s /q ".venv"
pause
exit /b 1
