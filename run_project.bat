@echo off
title Brew & Bloom - Launcher
cd /d "%~dp0"

echo ============================================================
echo   Brew ^& Bloom - Real-Time Two-Way Cafe Management System
echo ============================================================
echo.

if not exist ".env" (
    echo [WARNING] .env file not found!
    echo Please copy .env.example to .env and configure your MySQL credentials.
    echo Continuing anyway - the apps will display a setup guide if MySQL is not ready.
    echo.
)

set "PYTHON_EXE=python"
if exist ".venv\Scripts\python.exe" (
    set "PYTHON_EXE=.venv\Scripts\python.exe"
    echo [OK] Using virtual environment: .venv\Scripts\python.exe
) else (
    echo [INFO] .venv not found, using system Python.
)

echo.
echo [1/3] Starting FastAPI Backend on http://127.0.0.1:8000 ...
start "Brew & Bloom - FastAPI Backend" cmd /k "cd /d "%~dp0" && "%PYTHON_EXE%" -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload"

timeout /t 3 /nobreak >nul

echo [2/3] Starting Customer Application on http://localhost:8501 ...
start "Brew & Bloom - Customer App" cmd /k "cd /d "%~dp0" && "%PYTHON_EXE%" -m streamlit run frontend/customer_app.py --server.port 8501"

echo [3/3] Starting Admin Application on http://localhost:8502 ...
start "Brew & Bloom - Admin App" cmd /k "cd /d "%~dp0" && "%PYTHON_EXE%" -m streamlit run frontend/admin_app.py --server.port 8502"

echo.
echo All three services launched in separate terminal windows:
echo   - Backend API & Docs : http://127.0.0.1:8000/docs
echo   - Customer App       : http://localhost:8501
echo   - Admin App          : http://localhost:8502
echo.
pause
