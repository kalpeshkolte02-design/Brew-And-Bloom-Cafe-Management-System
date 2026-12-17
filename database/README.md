# Brew & Bloom – Database Setup Guide

## 1. Prerequisites
- **MySQL Server 8.0+** installed locally on Windows (or MySQL Workbench / MySQL Shell).
- A `.env` file in the root `Brew_And_Bloom/` folder copied from `.env.example`:
  ```env
  DB_HOST=localhost
  DB_PORT=3306
  DB_USER=root
  DB_PASSWORD=your_actual_mysql_password
  DB_NAME=brew_and_bloom
  ```

## 2. Option A: Automatic Initialization (Recommended)
Once your `.env` file has your MySQL credentials, activate your Python virtual environment and run:

```bash
python -m backend.database.init_db
```

This script will:
1. Connect to your MySQL server and create the `brew_and_bloom` database if it does not exist.
2. Create all 12 relational tables via SQLAlchemy models.
3. Seed sample categories, products, ingredients, recipe mappings, promotional codes, and demo accounts:
   - **Admin**: `admin@brewandbloom.com` / `Admin@123`
   - **Customer**: `customer@brewandbloom.com` / `Customer@123`

## 3. Option B: Manual SQL Execution
If you prefer running SQL directly in MySQL Workbench or the `mysql` CLI:

```bash
mysql -u root -p < database/schema.sql
mysql -u root -p < database/seed_data.sql
```

Then run `python -m backend.database.init_db` to ensure the demo user accounts with bcrypt-hashed passwords are created.
