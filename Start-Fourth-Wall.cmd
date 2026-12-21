@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv
    if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -c "import PySide6.QtSvg, PIL, numpy, pytest" 2>nul
if errorlevel 1 (
    ".venv\Scripts\python.exe" -m pip install -r requirements-fourth-wall.txt
    if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -m fourth_wall
if errorlevel 1 goto fail
exit /b 0
:fail
echo Fourth Wall could not start. See the message above.
pause
exit /b 1
