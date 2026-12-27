@echo off
setlocal
cd /d %~dp0
echo [1/2] Building UI...
cd web || exit /b 1
call npm run build || exit /b 1
cd ..
echo [2/2] PyCrucible bundle...
if exist app\launcher.exe del /q app\launcher.exe
if exist app if not exist app\nul del /q app
if not exist app mkdir app || exit /b 1
call uvx pycrucible -e . -o ./app/launcher.exe || exit /b 1
echo Bundle ready: app\launcher.exe
