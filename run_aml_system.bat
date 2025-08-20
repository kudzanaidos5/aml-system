@echo off
title AML Financial Intelligence System
color 0A

echo.
echo ==================================================
echo    🕵️ AML Financial Intelligence System
echo ==================================================
echo.
echo Choose which system to run:
echo.
echo 1. Enhanced AML System (Recommended)
echo 2. Original AML System
echo 3. Install Dependencies
echo 4. Exit
echo.

set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" (
    echo.
    echo 🚀 Starting Enhanced AML System...
    echo The system will open in your default web browser.
    echo Press Ctrl+C to stop the system.
    echo.
    python -m streamlit run enhanced_aml_system.py
    goto end
)

if "%choice%"=="2" (
    echo.
    echo 🚀 Starting Original AML System...
    echo The system will open in your default web browser.
    echo Press Ctrl+C to stop the system.
    echo.
    python -m streamlit run app.py
    goto end
)

if "%choice%"=="3" (
    echo.
    echo 📦 Installing Dependencies...
    python -m pip install -r requirements.txt
    echo.
    echo ✅ Dependencies installed successfully!
    pause
    goto end
)

if "%choice%"=="4" (
    echo.
    echo 👋 Goodbye!
    pause
    goto end
)

echo.
echo ❌ Invalid choice. Please enter 1, 2, 3, or 4.
pause

:end
echo.
echo Press any key to exit...
pause >nul
