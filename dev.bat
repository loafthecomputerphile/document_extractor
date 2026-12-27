@echo off
setlocal
cd /d %~dp0
start "Vite dev server" cmd /c "cd /d %~dp0web && npm run dev"
set VITE_DEV_URL=http://localhost:5173
rem ponytail: fixed 3s wait; Vite can be slower on a cold start. Add a port-readiness loop if it races.
timeout /t 3 /nobreak >nul
call uv run main.py
