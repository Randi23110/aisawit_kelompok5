@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto not_ready
call .venv\Scripts\activate.bat
python code\weekly_report.py
pause
goto end

:not_ready
echo .venv belum siap. Jalankan setup.bat terlebih dahulu.
pause

:end