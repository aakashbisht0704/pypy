@echo off
echo Installing ML Service Dependencies...
echo.

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing Python packages...
pip install -r requirements.txt

echo.
echo Installation complete!
echo.
echo To start the ML service:
echo 1. Activate the virtual environment: venv\Scripts\activate.bat
echo 2. Run: python start_server.py
echo.
pause
