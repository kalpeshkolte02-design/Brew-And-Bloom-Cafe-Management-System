# Brew & Bloom – Windows 10/11 & VS Code Setup Guide

## Step 1: Install Prerequisites
1. **Python 3.10+** (check `Add Python to PATH` during installation).
2. **MySQL Server 8.0+** (using MySQL Installer for Windows). Remember your `root` password.
3. **VS Code** with the official **Python** extension.

## Step 2: Set Up Virtual Environment
Open `Brew_And_Bloom` in VS Code (`File -> Open Folder`), open a PowerShell terminal (`Ctrl + ~`), and run:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
*(If PowerShell blocks script execution, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.)*

## Step 3: Configure `.env`
Copy `.env.example` to `.env`:
```powershell
copy .env.example .env
```
Open `.env` and replace `YOUR_PASSWORD` with your actual MySQL password:
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=brew_and_bloom
```

## Step 4: Initialize MySQL Database
Run the initialization script:
```powershell
python -m backend.database.init_db
```
This creates the `brew_and_bloom` database, all 12 tables, and seeds sample products, ingredients, promos, and demo accounts.

## Step 5: Start All Three Applications
You can run `run_project.bat` (double-click in File Explorer or run `.\run_project.bat` in terminal), **or** start each in its own VS Code terminal:
1. **Backend**: `uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload`
2. **Customer App**: `streamlit run frontend/customer_app.py --server.port 8501`
3. **Admin App**: `streamlit run frontend/admin_app.py --server.port 8502`

## Troubleshooting
- **Database disconnected banner**: Verify MySQL Windows service (`MySQL80`) is running in `services.msc`, check `DB_PASSWORD` in `.env`, and re-run `python -m backend.database.init_db`.
- **Port already in use**: Close any old terminal windows running `uvicorn` or `streamlit` before relaunching.
- **ModuleNotFoundError**: Make sure your `.venv` is activated and you run commands from the `Brew_And_Bloom` root directory.
