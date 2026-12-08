# Paragon Restaurant Management System

A Django MVT application for restaurant operations, backed by the existing MySQL `restaurant_management` database.

## Local setup

1. Make sure MySQL is running and the existing database tables are available.
2. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and set your MySQL username, password, host, port, and a private `DJANGO_SECRET_KEY`.
5. Start the development server:

   ```powershell
   python manage.py runserver
   ```

   Open `http://127.0.0.1:8000/`.

The five restaurant models map to the existing MySQL tables with `managed = False`. The initial Django migration records model state only; its SQL for these tables is a no-op. No migrations were applied during setup, and the application does not create, drop, or replace the existing tables. Keep `managed = False` on these models. No fixture or sample data is loaded. The admin app is available at `/admin/` only if Django's separate built-in auth/session tables have been provisioned.

## Features

- Dashboard metrics and recent orders
- Menu, category, and customer management with history-safe deletion checks
- Transactional order placement with availability and quantity validation
- Order status workflow and kitchen board
- Printable invoices without unconfigured taxes or discounts
- Search, filtering, sorting, and operational reports
