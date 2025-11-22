@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
cd wasm
C:\Users\bipra\.cargo\bin\cargo.exe build --target wasm32-unknown-unknown --release
if %errorlevel% equ 0 (
    echo WebAssembly build successful!
    C:\Users\bipra\.cargo\bin\cargo.exe install wasm-pack
    C:\Users\bipra\.cargo\bin\wasm-pack.exe build --target web
    echo All WebAssembly components built successfully!
) else (
    echo WebAssembly build failed
)
pause