@echo off
title IndicVision AI Launcher
echo ========================================================
echo         Launching IndicVision AI Platform
echo ========================================================

echo [1/3] Starting FastAPI Backend (Port 8000)...
start "IndicVision AI Backend (Port 8000)" cmd /k "cd /d %~dp0 && .\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000"

timeout /t 3 /nobreak >nul

echo [2/3] Starting Vite Frontend (Port 5173)...
start "IndicVision AI Frontend (Port 5173)" cmd /k "cd /d %~dp0frontend && npm run dev"

timeout /t 3 /nobreak >nul

echo [3/3] Launching web app in default browser...
start http://localhost:5173

echo ========================================================
echo IndicVision AI is running!
echo Frontend: http://localhost:5173
echo Backend API: http://127.0.0.1:8000/docs
echo ========================================================
pause
