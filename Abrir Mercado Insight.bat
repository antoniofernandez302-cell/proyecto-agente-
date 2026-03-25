@echo off
cd /d "%~dp0"
echo Iniciando Mercado Insight...
python -m streamlit run app.py --server.headless false
pause
