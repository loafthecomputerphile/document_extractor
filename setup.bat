@echo off
setlocal
cd /d %~dp0
echo [1/4] Python venv + lockfile...
call uv sync || exit /b 1
echo [2/4] Frontend dependencies...
cd web || exit /b 1
call npm install || exit /b 1
call npm install -D @preact/preset-vite tailwindcss @tailwindcss/vite tw-animate-css typescript @types/node @types/react @types/react-dom || exit /b 1
call npm install wouter @preact/signals || exit /b 1
call npm install lucide-react class-variance-authority || exit /b 1
echo [3/4] shadcn components...
call npx --yes shadcn@latest add button card input label dialog tabs badge separator table select dropdown-menu -y || exit /b 1
echo [4/4] First UI build...
call npm run build || exit /b 1
cd ..
echo Done. Next: dev.bat or build.bat.
