@echo off
echo Installing Visual Studio Build Tools with C++ workload...
echo This requires administrator privileges.
echo.
echo Right-click this file and select "Run as administrator"
echo.
vs_buildtools_cpp.exe --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended --quiet --wait
if %errorlevel% equ 0 (
    echo Build tools installed successfully!
    echo Now building WebAssembly module...
    cd wasm
    "C:\Users\bipra\.cargo\bin\cargo.exe" build --target wasm32-unknown-unknown --release
    if %errorlevel% equ 0 (
        echo Installing wasm-pack...
        "C:\Users\bipra\.cargo\bin\cargo.exe" install wasm-pack
        echo Building wasm-pack module...
        "C:\Users\bipra\.cargo\bin\wasm-pack.exe" build --target web
        echo WebAssembly module built successfully!
    ) else (
        echo WebAssembly build failed. Check C++ tools installation.
    )
) else (
    echo Build tools installation failed or was cancelled.
)
pause