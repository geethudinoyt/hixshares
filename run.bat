@echo off
title HixShares - YouTube Storage System

echo ========================================
echo      HixShares - YouTube Storage System
echo ========================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.7 or higher
    pause
    exit /b 1
)

:: Check if required packages are installed
echo Checking required packages...
pip show numpy >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing required packages...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo Failed to install required packages
        pause
        exit /b 1
    )
)

echo.
echo Choose an option:
echo 1. Command Line Interface
echo 2. Graphical User Interface
echo 3. Install as Windows Executable
echo 4. Exit
echo.

set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" (
    cls
    python hixshares.py --help
    echo.
    echo Example usage:
    echo Encode: python hixshares.py encode input.txt output.mp4
    echo Decode: python hixshares.py decode input.mp4 output.txt
    echo.
    echo Press any key to continue...
    pause >nul
    python hixshares.py
) else if "%choice%"=="2" (
    cls
    echo Starting Graphical Interface...
    python hixshares_gui.py
) else if "%choice%"=="3" (
    cls
    echo Installing as Windows executable...
    echo This will create hixshares.exe in the current directory
    echo.
    
    :: Check if pyinstaller is installed
    pip show pyinstaller >nul 2>&1
    if %errorlevel% neq 0 (
        echo Installing PyInstaller...
        pip install pyinstaller
    )
    
    :: Create executable
    pyinstaller --onefile --windowed --name=hixshares hixshares_gui.py
    
    if exist "dist\hixshares.exe" (
        copy "dist\hixshares.exe" "hixshares.exe" >nul
        echo.
        echo Success! hixshares.exe created successfully.
        echo You can now run hixshares.exe directly.
        echo.
        del /q /s build dist >nul 2>&1
        rmdir /q build dist >nul 2>&1
    ) else (
        echo Failed to create executable
    )
    pause
) else if "%choice%"=="4" (
    exit /b 0
) else (
    echo Invalid choice
    pause
    goto :eof
)

pause