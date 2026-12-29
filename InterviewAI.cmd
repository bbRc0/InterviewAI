@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo InterviewAI sanal ortami bulunamadi. Kurulum icin PROJE.md dosyasina bak.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8518 --browser.serverAddress 127.0.0.1
if errorlevel 1 pause
