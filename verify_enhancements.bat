@echo off
REM ✅ Enhancement Verification Checklist (Windows)
REM Run this to verify all enhancements are in place

echo ============================================================
echo.
echo  🔍 AI Financial Advisor - Enhancement Verification
echo.
echo ============================================================
echo.

echo 📁 Checking file structure...
echo.

REM Check main files
if exist "app.py" (
    echo ✅ app.py exists
) else (
    echo ❌ app.py missing
)

if exist "expert_system.py" (
    echo ✅ expert_system.py exists
) else (
    echo ❌ expert_system.py missing
)

if exist "ml_model.py" (
    echo ✅ ml_model.py exists
) else (
    echo ❌ ml_model.py missing
)

if exist "requirements.txt" (
    echo ✅ requirements.txt exists
) else (
    echo ❌ requirements.txt missing
)

if exist "data\financial_training_data.csv" (
    echo ✅ data/financial_training_data.csv exists
) else (
    echo ❌ data/financial_training_data.csv missing
)

echo.
echo 📚 Checking documentation files...
echo.

if exist "README.md" (
    echo ✅ README.md exists
) else (
    echo ❌ README.md missing
)

if exist "GETTING_STARTED.txt" (
    echo ✅ GETTING_STARTED.txt exists
) else (
    echo ❌ GETTING_STARTED.txt missing
)

if exist "ENHANCEMENTS.md" (
    echo ✅ ENHANCEMENTS.md exists
) else (
    echo ❌ ENHANCEMENTS.md missing
)

if exist "ENHANCEMENT_SUMMARY.md" (
    echo ✅ ENHANCEMENT_SUMMARY.md exists
) else (
    echo ❌ ENHANCEMENT_SUMMARY.md missing
)

echo.
echo ✨ File structure verification complete!
echo.
echo Next steps:
echo.
echo   1. pip install -r requirements.txt
echo   2. streamlit run app.py
echo.
echo ============================================================
pause

