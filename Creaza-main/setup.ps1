# Install Node.js
Write-Host "Installing Node.js..."
Invoke-WebRequest -Uri "https://nodejs.org/dist/v20.11.0/node-v20.11.0-x64.msi" -OutFile "nodejs.msi"
Start-Process msiexec.exe -Wait -ArgumentList '/I nodejs.msi /quiet'
Remove-Item nodejs.msi

# Install Rust
Write-Host "Installing Rust..."
Invoke-WebRequest -Uri "https://forge.rust-lang.org/infra/channel-layout.html" -OutFile "rustup-init.exe"
Start-Process rustup-init.exe -Wait -ArgumentList '-y'
Remove-Item rustup-init.exe

# Refresh PATH
$env:PATH = [System.Environment]::GetEnvironmentVariable("PATH","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("PATH","User")

# Install wasm-pack
cargo install wasm-pack

# Install project dependencies
Write-Host "Installing backend dependencies..."
Set-Location backend
npm install

Write-Host "Installing frontend dependencies..."
Set-Location ..\frontend
npm install

Write-Host "Building WebAssembly..."
Set-Location ..\wasm
cargo build --target wasm32-unknown-unknown --release
wasm-pack build --target web

Write-Host "All dependencies installed!"