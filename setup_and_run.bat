@echo off
REM Setup and run AI Financial Advisor
REM Navigate to the project folder (no spaces issue)

cd /d "%~dp0"
echo Current folder: %cd%

REM Create venv
echo Creating virtual environment...
python -m venv .venv_clean

REM Activate venv
echo Activating virtual environment...
call .venv_clean\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip setuptools wheel

REM Install requirements
echo Installing packages...
pip install streamlit pandas scikit-learn matplotlib plotly numpy

REM Run the app
echo Launching AI Financial Advisor...
python -m streamlit run app.py

REM Keep window open if error
pause
