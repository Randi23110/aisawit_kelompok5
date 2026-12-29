@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\streamlit.exe" goto not_ready
call .venv\Scripts\activate.bat
streamlit run code\app.py
goto end

:not_ready
echo .venv belum siap. Jalankan setup.bat terlebih dahulu.
pause

:end