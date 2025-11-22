@echo off
echo Manual installation required:
echo.
echo 1. Install Node.js from: https://nodejs.org/en/download/
echo 2. Install Rust from: https://rustup.rs/
echo 3. Restart command prompt after installation
echo 4. Run the following commands:
echo.
echo    cd backend
echo    npm install
echo.
echo    cd ../frontend  
echo    npm install
echo.
echo    cd ../wasm
echo    rustup target add wasm32-unknown-unknown
echo    cargo install wasm-pack
echo    cargo build --target wasm32-unknown-unknown --release
echo    wasm-pack build --target web
echo.
echo AI service dependencies are already installed.
pause