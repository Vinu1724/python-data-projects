@echo off
cd /d %~dp0
echo Starting GymDesk... your browser will open in 2 seconds.
echo Keep this window open. Press Ctrl+C to stop.
start "" cmd /c "timeout /t 2 >nul && start http://localhost:8000"
py app.py
pause
