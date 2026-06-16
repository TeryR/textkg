@echo off
REM Text → Graph Web App
REM Set your DeepSeek API key here (or it will ask in the sidebar)
set OPENAI_API_KEY=sk-fd3d70813bb7467789eb7481dae1f3c8
set OPENAI_BASE_URL=https://api.deepseek.com

cd /d "%~dp0\.."
python -m streamlit run prototype/app.py --server.port 8501
pause
