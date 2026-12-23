@echo off
setlocal
cd /d "%~dp0"
title ARIC - One Round - Windows render
echo ARIC  ^|  One Round    -    Blender 5.2 LTS / OptiX
echo 1. Check installed tools
echo 2. Benchmark eight frames using OptiX
echo 3. Render or resume the whole film and encode the MP4
echo 4. Assemble a complete shared frame set
echo 5. Exit
choice /c 12345 /n /m "Choose 1-5: "
if errorlevel 5 exit /b 0
if errorlevel 4 (set "JOB=assemble") else if errorlevel 3 (set "JOB=full") else if errorlevel 2 (set "JOB=test") else (set "JOB=check")
where py >nul 2>&1
if errorlevel 1 (
    python render.py %JOB%
) else (
    py -3 render.py %JOB%
)
if errorlevel 1 (
    echo Render command stopped. Read the error above and see cinema\README.md.
    pause
    exit /b 1
)
echo Done. See the output path above.
pause
