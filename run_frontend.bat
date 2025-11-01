@echo off
echo ========================================
echo    Starting SmartShop Frontend Server
echo ========================================
echo.

cd /d "%~dp0\frontend"

echo Checking Node.js installation...
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js 16 or higher
    pause
    exit /b 1
)

echo.
echo Installing/Updating dependencies...
call npm install

echo.
echo Starting Vite development server on http://localhost:5173
echo.
echo Press Ctrl+C to stop the server
echo.

call npm run dev

pause







