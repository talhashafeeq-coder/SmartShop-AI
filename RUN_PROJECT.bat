@echo off
title SmartShop - Starting Servers
color 0A

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║                                                            ║
echo ║            🛒 SmartShop Recommender System 🛒             ║
echo ║                                                            ║
echo ║              Starting Backend and Frontend...              ║
echo ║                                                            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"

echo [1/4] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)
echo ✅ Python found

echo.
echo [2/4] Checking Node.js installation...
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js 16 or higher
    pause
    exit /b 1
)
echo ✅ Node.js found

echo.
echo [3/4] Installing backend dependencies...
pip install -r backend\requirements.txt --quiet
echo ✅ Backend dependencies ready

echo.
echo [4/4] Installing frontend dependencies...
cd frontend
call npm install --silent
cd ..
echo ✅ Frontend dependencies ready

echo.
echo ════════════════════════════════════════════════════════════
echo.
echo 🚀 Starting servers...
echo.
echo Backend:  http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo Frontend: http://localhost:5173
echo.
echo ════════════════════════════════════════════════════════════
echo.
echo Opening in new windows...
echo Press Ctrl+C in each window to stop servers
echo.

:: Start backend in new window
start "SmartShop Backend" cmd /k "cd /d "%~dp0" && python backend\api.py"

:: Wait 3 seconds for backend to start
timeout /t 3 /nobreak >nul

:: Start frontend in new window
start "SmartShop Frontend" cmd /k "cd /d "%~dp0\frontend" && npm run dev"

:: Wait 2 seconds then open browser
timeout /t 5 /nobreak >nul

echo.
echo ✅ Both servers are starting...
echo.
echo Opening browser in 5 seconds...
timeout /t 5 /nobreak >nul

:: Open browser
start http://localhost:5173

echo.
echo ════════════════════════════════════════════════════════════
echo.
echo ✅ SmartShop is ready!
echo.
echo 📱 Frontend: http://localhost:5173
echo 🔧 Backend API: http://localhost:8000
echo 📚 API Documentation: http://localhost:8000/docs
echo.
echo To stop the servers, close the terminal windows or press Ctrl+C
echo.
echo ════════════════════════════════════════════════════════════
echo.

pause
