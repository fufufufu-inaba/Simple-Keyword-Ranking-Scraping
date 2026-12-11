@echo off
setlocal
pushd "%~dp0" || (
    echo Could not open the project folder.
    pause
    exit /b 1
)

if exist "venv\Scripts\python.exe" (
    "venv\Scripts\python.exe" "seo_rank_checker.py"
    goto finish
)
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" "seo_rank_checker.py"
    goto finish
)

python -c "import sys" >nul 2>&1
if not errorlevel 1 (
    python "seo_rank_checker.py"
    goto finish
)

py -3 -c "import sys" >nul 2>&1
if not errorlevel 1 (
    py -3 "seo_rank_checker.py"
    goto finish
)

echo Python 3 was not found. Install Python 3 and run this file again.
popd
pause
exit /b 1

:finish
set "exit_code=%errorlevel%"
popd
if not "%exit_code%"=="0" pause
exit /b %exit_code%
