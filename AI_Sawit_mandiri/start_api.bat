@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\uvicorn.exe" goto not_ready
call .venv\Scripts\activate.bat
uvicorn code.api:app --host 0.0.0.0 --port 8000
goto end

:not_ready
echo .venv belum siap. Jalankan setup.bat terlebih dahulu.
pause

:end