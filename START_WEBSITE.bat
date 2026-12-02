@echo off
setlocal enabledelayedexpansion
title REC Canteen Connect - Rajalakshmi Engineering College
color 5F

echo ======================================================================
echo    REC CANTEEN CONNECT - MULTI-CANTEEN PRE-ORDERING & QUEUE SYSTEM
echo             Rajalakshmi Engineering College (REC), Chennai
echo ======================================================================
echo.

:: 1. Navigate to Project Directory
cd /d "%~dp0"
set "PYTHONPATH=%~dp0"

:: 2. Identify Python Executable
set "PYTHON_EXE=python"
if exist "%~dp0..\python311\python.exe" (
    set "PYTHON_EXE=%~dp0..\python311\python.exe"
) else if exist "%~dp0python311\python.exe" (
    set "PYTHON_EXE=%~dp0python311\python.exe"
) else (
    where python >nul 2>nul
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Python 3 was not found in PATH or project folder.
        echo Please ensure Python 3.10+ is installed.
        pause
        exit /b 1
    )
)

echo [*] Using Python: %PYTHON_EXE%

:: 3. Verify / Install Dependencies
echo [*] Checking backend dependencies...
"%PYTHON_EXE%" -c "import flask, sqlalchemy, qrcode, PIL" >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [*] Installing missing dependencies from requirements.txt...
    "%PYTHON_EXE%" -m pip install -r "%~dp0requirements.txt"
)

:: 4. Start Flask Server in a Dedicated Window
echo [*] Starting Flask Application Server on http://127.0.0.1:5000 ...
set "DEBUG=False"
start "REC Canteen Connect Server" cmd.exe /k "cd /d ""%~dp0"" && set PYTHONPATH=%~dp0&& ""%PYTHON_EXE%"" backend\app.py"

:: 5. Wait for Server to Initialize
echo [*] Waiting for web server to initialize...
timeout /t 3 /nobreak >nul

:: 6. Launch Default Web Browser
echo [*] Opening student web portal in browser...
start http://127.0.0.1:5000

echo.
echo ======================================================================
echo  [SUCCESS] APPLICATION IS RUNNING!
echo ======================================================================
echo.
echo  Student Website:   http://127.0.0.1:5000
echo  Admin Portal:      http://127.0.0.1:5000/admin/login
echo.
echo  Authorized Administrators:
echo    1. bharath.s.2025.csd@rajalakshmi.edu.in   (Password: 251701009)
echo    2. abdulrahim.u.2025.csd@rajalakshmi.edu.in (Password: 251701001)
echo.
echo  Demo Student Credentials:
echo    Email: student@rajalakshmi.edu.in  (Password: student123)
echo.
echo  Keep the server window open while using the application.
echo ======================================================================
pause
