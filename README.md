# Brew & Bloom – Real-Time Two-Way Café Management System

A complete, commercial-style café management platform with two independent **Streamlit** applications (**Customer App** & **Admin App**) communicating in real time over **FastAPI REST APIs** and **WebSockets**, backed by a shared **MySQL** relational database.

## Default Local Addresses
- **FastAPI Backend**: `http://127.0.0.1:8000`
- **Swagger API Docs**: `http://127.0.0.1:8000/docs`
- **Customer Application**: `http://localhost:8501`
- **Admin Application**: `http://localhost:8502`

## Quick Start (Windows 10/11 & VS Code)
1. **Extract & Open**: Extract `Brew_And_Bloom.zip` and open the `Brew_And_Bloom` folder in VS Code.
2. **Create Virtual Environment & Install Dependencies**:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. **Configure Environment Variables**:
   Copy `.env.example` to `.env` and set your MySQL password:
   ```env
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=YOUR_ACTUAL_MYSQL_PASSWORD
   DB_NAME=brew_and_bloom
   ```
4. **Initialize MySQL Schema & Seed Data**:
   ```powershell
   python -m backend.database.init_db
   ```
5. **Launch All Services**:
   Double-click `run_project.bat` or run it from the terminal to open the Backend, Customer App, and Admin App in separate windows.

## Demo Accounts (Seeded by `init_db.py`)
- **Admin Portal**: `admin@brewandbloom.com` / `Admin@123`
- **Customer App**: `customer@brewandbloom.com` / `Customer@123`

## Automated Tests
Run the backend test suite (uses an isolated SQLite test database so your MySQL data stays untouched):
```powershell
pytest -v
```

## Documentation
- [Architecture Overview](docs/architecture.md)
- [Database Design](docs/database_design.md)
- [REST & WebSocket API Reference](docs/api_documentation.md)
- [Windows & MySQL Setup Guide](docs/setup_guide.md)
