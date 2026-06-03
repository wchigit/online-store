# Online Store

A full-stack online store built with FastAPI, Jinja2, SQLAlchemy, Alembic, and MySQL.

## Features
- Server-side rendered storefront with Jinja2 templates
- Product listing and product detail pages
- LocalStorage-backed shopping cart with checkout flow
- Orders API and orders history page
- SQLAlchemy models with Alembic migration
- Seed script with demo data
- MySQL database via Docker Compose

## Project Structure
```text
online-store/
├── docker-compose.yml
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── alembic.ini
├── alembic/
│   ├── env.py
│   └── versions/
│       └── 001_initial_schema.py
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models/
│   ├── routes/
│   ├── templates/
│   └── static/
└── seed.py
```

## Setup
1. Copy the example environment file.
   ```powershell
   Copy-Item .env.example .env
   ```
2. Create a virtual environment.
   ```powershell
   python -m venv .venv
   ```
3. Install dependencies.
   ```powershell
   .\.venv\Scripts\pip install -r requirements.txt
   ```
4. Start MySQL.
   ```powershell
   docker-compose up -d
   ```
5. Run the migration.
   ```powershell
   .\.venv\Scripts\alembic upgrade head
   ```
6. Seed the database.
   ```powershell
   .\.venv\Scripts\python seed.py
   ```
7. Start the app.
   ```powershell
   .\.venv\Scripts\uvicorn app.main:app --reload
   ```

Then open http://127.0.0.1:8000.

## API Endpoints
- `GET /api/products`
- `GET /api/products/{product_id}`
- `GET /api/orders`
- `POST /api/orders`

## Demo Checkout
The UI stores cart items in `localStorage`. Checkout sends the cart to `/api/orders` for the demo user created by `seed.py`.
