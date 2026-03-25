@echo off
echo Iniciando FinAgent...
cd /d "%~dp0"
python -m streamlit run app.py
pause
