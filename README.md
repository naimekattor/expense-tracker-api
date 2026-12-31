# Personal Expense Tracker API

A FastAPI REST API for tracking personal income and expenses with JWT authentication, PostgreSQL (SQLAlchemy ORM), filtering, and Pytest tests.

## Local Setup

```bash
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Interactive API docs: `http://127.0.0.1:8000/docs`

## Run Tests

```bash
pytest
```

## Main Endpoints

- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login and get JWT access token
- `POST /transactions` - Create a transaction
- `GET /transactions` - Get all transactions for logged-in user
- `GET /transactions/{transaction_id}` - Get a single transaction
- `PUT /transactions/{transaction_id}` - Update a transaction
- `DELETE /transactions/{transaction_id}` - Delete a transaction
- `GET /transactions/filter` - Filter by `type`, `category`, `minimum_amount`, `maximum_amount`

## Deploy on Render

1. Create a PostgreSQL database (Render PostgreSQL or Neon).
2. Create a new **Web Service** on Render connected to this GitHub repo.
3. **Build Command:** `pip install -r requirements.txt`
4. **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Set environment variables: `DATABASE_URL`, `SECRET_KEY`.
