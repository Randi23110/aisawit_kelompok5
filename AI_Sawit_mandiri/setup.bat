@echo off
cd /d "%~dp0"
echo === Setup AI Sawit Mandiri ===
echo.

python -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>nul
if errorlevel 1 goto no_python

if not exist ".venv\Scripts\python.exe" (
    echo [1/5] Membuat virtual environment .venv...
    python -m venv .venv
    if errorlevel 1 goto venv_err
)

echo [2/5] Memasang library Python...
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 goto pip_err

echo [3/5] Membuat data contoh produksi...
python code\make_data.py

echo [4/5] Menjalankan pengujian offline...
python -m unittest discover -s tests -v

where ollama >nul 2>nul
if errorlevel 1 goto no_ollama

echo [5/5] Mengunduh model Ollama dan membangun indeks...
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
python code\indexer.py
goto done

:no_python
echo [ERROR] Python 3.10+ belum terpasang atau belum aktif di PATH.
echo.
echo Pasang Python 3.11 dengan perintah berikut di PowerShell:
echo   winget install Python.Python.3.11
echo.
echo Atau unduh dari https://www.python.org/downloads/
echo Pastikan mencentang "Add Python to PATH" saat instalasi,
echo lalu tutup dan jalankan ulang setup.bat.
goto end_pause

:venv_err
echo [ERROR] Gagal membuat .venv.
goto end_pause

:pip_err
echo [ERROR] Gagal memasang dependensi Python.
goto end_pause

:no_ollama
echo.
echo [INFO] Python sudah siap, tetapi Ollama belum terpasang di PATH.
echo Pasang Ollama dari https://ollama.com/download atau jalankan di PowerShell:
echo   winget install Ollama.Ollama
echo.
echo Setelah Ollama terpasang, jalankan ulang setup.bat atau jalankan manual:
echo   ollama pull qwen2.5:3b
echo   ollama pull nomic-embed-text
echo   .venv\Scripts\python.exe code\indexer.py
goto end_pause

:done
echo.
echo === Setup selesai! Jalankan start_app.bat untuk membuka web. ===

:end_pause
echo.
pause