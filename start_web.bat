@echo off
echo ==========================================
echo    File Converter Pro - Web Application
echo ==========================================
echo.

cd /d "%~dp0"
cd web

echo Starting web server...
echo.
echo ================================================
echo   OPEN YOUR BROWSER AT: http://localhost:5000
echo ================================================
echo.
echo Press Ctrl+C to stop the server
echo.

"..\.venv\Scripts\python.exe" app.py 2>NUL || python app.py
