# Expense Tracker REST API

A modular, RESTful backend API built with **FastAPI**, **SQLAlchemy**, and **SQLite** for tracking personal expenses, filtering spending by category, and computing real-time expense summaries.

---

## Key Features

- **Full CRUD Operations:** Create, read, update, and delete expense records with persistent SQLite storage.
- **Strict Input Validation:** Enforces positive transaction amounts (`amount > 0`) and structured request/response schemas using **Pydantic**.
- **Case-Insensitive Filtering:** Filter expenses dynamically via optional query parameters (`GET /expenses?category=food`).
- **Spending Analytics:** Dedicated aggregation endpoint (`GET /expenses/summary`) returning total expense count and cumulative spend.
- **Clean Error Handling & Dynamic Updates:** Returns compliant HTTP status codes (`200`, `404`, `422`) and updates database records dynamically using `model_dump()` and `setattr()`.
- **Interactive API Documentation:** Auto-generated Swagger UI (`/docs`) and ReDoc (`/redoc`) out of the box.

---

## Tech Stack

- **Framework:** FastAPI (Python 3.10+)
- **Database & ORM:** SQLite, SQLAlchemy
- **Data Validation:** Pydantic v2
- **ASGI Server:** Uvicorn (`fastapi-cli`)

---

## Project Architecture

```text
expense-tracker-api/
├── database.py         # SQLAlchemy engine, SessionLocal factory, and declarative Base
├── models.py           # SQLAlchemy ORM database table definitions (expenses)
├── main.py             # FastAPI app initialization, Pydantic schemas, dependency injection, and API routes
├── requirements.txt    # Project dependencies
├── .gitignore          # Excludes virtual environment, cache files, and local SQLite .db files
└── README.md           # Project documentation
```

---
