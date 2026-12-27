@echo off
setlocal
cd /d %~dp0
call uv add -r requirements.txt || exit /b 1
echo requirements.txt folded into pyproject.toml + uv.lock.
