@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv
  if errorlevel 1 (
    echo Python 3.12 is required. Please install Python or create the virtual environment manually.
    pause
    exit /b 1
  )
)
".venv\Scripts\python.exe" -c "import fastapi, uvicorn, httpx, pymupdf, PIL, multipart" >nul 2>&1
if errorlevel 1 (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 (
    echo Dependency installation failed. Check your internet connection and the error above.
    pause
    exit /b 1
  )
)
echo Open http://127.0.0.1:8765 in your browser.
echo Press Ctrl+C to stop the application.
".venv\Scripts\python.exe" -m uvicorn main:app --host 127.0.0.1 --port 8765
pause
