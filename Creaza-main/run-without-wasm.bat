@echo off
echo Starting Creaza Image Editor (without WebAssembly)
echo.
echo Starting backend server...
start "Backend" cmd /c "cd backend && \"C:\Program Files\nodejs\npm.cmd\" start"
timeout /t 3 /nobreak >nul

echo Starting frontend...
start "Frontend" cmd /c "cd frontend && \"C:\Program Files\nodejs\npm.cmd\" run dev"
timeout /t 3 /nobreak >nul

echo Starting AI service...
start "AI Service" cmd /c "cd ai-service && python main.py"

echo.
echo All services started!
echo Frontend: http://localhost:3000
echo Backend: http://localhost:5000  
echo AI Service: http://localhost:8000
echo.
echo Note: WebAssembly features disabled until C++ build tools installed
pause