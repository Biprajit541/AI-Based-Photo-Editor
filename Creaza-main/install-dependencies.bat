@echo off
echo Installing Backend Dependencies...
cd backend
call npm install
if %errorlevel% neq 0 (
    echo Error: npm not found. Please install Node.js first.
    pause
    exit /b 1
)

echo Installing Frontend Dependencies...
cd ..\frontend
call npm install
if %errorlevel% neq 0 (
    echo Error installing frontend dependencies
    pause
    exit /b 1
)

echo Installing AI Service Dependencies...
cd ..\ai-service
call pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Error: pip not found or failed. Please install Python first.
    pause
    exit /b 1
)

echo Building WebAssembly Module...
cd ..\wasm
call cargo build --target wasm32-unknown-unknown --release
if %errorlevel% neq 0 (
    echo Error: cargo not found. Please install Rust first.
    pause
    exit /b 1
)

call wasm-pack build --target web
if %errorlevel% neq 0 (
    echo Error: wasm-pack not found. Please install wasm-pack.
    pause
    exit /b 1
)

echo All dependencies installed successfully!
pause