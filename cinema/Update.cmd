@echo off
setlocal
cd /d "%~dp0"
echo Close Blender and stop the renderer before updating.
choice /c YN /m "Fetch the latest main and fast-forward this clean clone"
if errorlevel 2 exit /b 0
where py >nul 2>&1
if errorlevel 1 (
    python sync.py
) else (
    py -3 sync.py
)
if errorlevel 1 (
    echo Update stopped. Review the message above.
    pause
    exit /b 1
)
pause
