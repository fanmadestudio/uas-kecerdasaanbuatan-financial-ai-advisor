@echo off
cd /d "%~dp0"
call .\.venv_clean\Scripts\activate.bat
python -m streamlit run app.py
pause
