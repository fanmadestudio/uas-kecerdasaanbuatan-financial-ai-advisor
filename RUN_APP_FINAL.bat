@echo off
REM =================================================================
REM SETUP & RUN: AI Financial Advisor dengan Financial Report Module
REM =================================================================

cd /d "%~dp0"
echo.
echo ==================== Setup & Run App ====================
echo Current folder: %cd%
echo.

REM Create fresh venv if not exists
if not exist ".venv_final\" (
    echo [1/5] Creating virtual environment...
    python -m venv .venv_final
) else (
    echo [1/5] Virtual environment exists, skipping creation...
)

REM Activate venv
echo [2/5] Activating venv...
call .venv_final\Scripts\activate.bat

REM Upgrade pip
echo [3/5] Upgrading pip...
python -m pip install --upgrade pip setuptools wheel -q

REM Install requirements
echo [4/5] Installing packages...
pip install -r requirements.txt -q

REM Test imports
echo [5/5] Testing imports...
python -c "from financial_report import *; print('✓ financial_report imports OK')" 2>nul
if %errorlevel% neq 0 (
    echo ✗ Import test failed!
    echo.
    echo Troubleshooting: Running detailed install...
    pip install -r requirements.txt --verbose
    pause
    exit /b 1
)

echo.
echo ============================================================
echo ✅ Setup complete! Launching AI Financial Advisor...
echo ============================================================
echo.
echo Features:
echo   • Tab 1: Analisis Cepat (Income/Expense) - EXISTING
echo   • Tab 2: Laporan Keuangan (Aset/Liabilitas) - NEW
echo   • Expert System diagnosis
echo   • Machine Learning prediction
echo   • Professional financial reports with visualizations
echo.
echo The app will open at: http://localhost:8501
echo Press Ctrl+C to stop the server
echo.

REM Run Streamlit
python -m streamlit run app.py

pause
