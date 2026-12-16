# Expense Tracker REST API

A multi-user, RESTful backend API built with **FastAPI**, **SQLAlchemy**, and **SQLite**, featuring **JWT authentication**, **Argon2 password hashing**, and strict per-user data isolation.

---

## Key Features

- **Multi-User Authentication & Security:** User registration (`/signup`) and OAuth2 password login (`/login`) powered by **PyJWT** access tokens and **Argon2** password hashing (`pwdlib`).
- **Strict Data Isolation:** Relational schema (`users` and `expenses` linked via `owner_id` foreign key) with dependency-injected route protection (`Depends(get_current_user)`) so users can only access and modify their own records.
- **Full CRUD Operations:** Create, read, update, and delete expense records with persistent SQLite storage.
- **Strict Input Validation:** Enforces positive transaction amounts (`amount > 0`), minimum password lengths, and structured request/response schemas using **Pydantic v2**.
- **Case-Insensitive Filtering & Analytics:** Filter expenses dynamically via query parameters (`GET /expenses?category=food`) and compute user-specific spending totals (`GET /expenses/summary`).
- **Interactive API Documentation:** Auto-generated Swagger UI (`/docs`) with built-in OAuth2 **Authorize** flow and ReDoc (`/redoc`).

---

## Tech Stack

- **Framework:** FastAPI (Python 3.10+)
- **Database & ORM:** SQLite, SQLAlchemy
- **Authentication & Security:** PyJWT, pwdlib (Argon2), OAuth2PasswordBearer
- **Data Validation:** Pydantic v2
- **ASGI Server:** Uvicorn (`fastapi-cli`)

---

## Project Architecture

```text
expense-tracker-api/
├── database.py         # SQLAlchemy engine, SessionLocal factory, and declarative Base
├── models.py           # Relational ORM models (UserDB and ExpenseDB with owner_id FK)
├── auth.py             # Argon2 password hashing, JWT token creation/verification, and get_current_user dependency
├── main.py             # FastAPI app, Pydantic schemas, auth endpoints, and protected expense routes
├── requirements.txt    # Project dependencies
├── .gitignore          # Excludes virtual environment, cache files, and local SQLite .db files
└── README.md           # Project documentation
```

---

## Local Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/manasvi-maheshwari/expense_tracker_api.git](https://github.com/manasvi-maheshwari/expense_tracker_api.git)
   cd expense_tracker_api
   ```

2. **Create and activate a virtual environment:**
   - **Windows:**
     ```bash
     python -m venv myenv
     myenv\Scripts\activate
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv myenv
     source myenv/bin/activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the development server:**
   ```bash
   fastapi dev main.py
   ```
   *(SQLite automatically generates `expenses.db` and creates the `users` and `expenses` tables on startup.)*

5. **Explore & Test via Swagger UI:**
   - Open `http://127.0.0.1:8000/docs`.
   - Register an account via `POST /signup`, then click **Authorize** at the top right and log in with your email and password to test protected `/expenses` endpoints.

---

## API Endpoints

### Authentication
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/signup` | Register a new user account (`email`, `password`) | No |
| `POST` | `/login` | Authenticate user and receive a Bearer JWT token | No |

### Expenses (Protected)
| Method | Endpoint | Description | Query / Body Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/expenses` | Retrieve all expenses for the logged-in user | Query: `?category=Food` *(optional)* |
| `GET` | `/expenses/summary` | Get total expense count and spend for the logged-in user | None |
| `POST` | `/expenses` | Create a new expense linked to the logged-in user | JSON Body (`title`, `amount`, `category`) |
| `PUT` | `/expenses/{expense_id}` | Update an existing expense owned by the user | Path: `expense_id` \| JSON Body |
| `DELETE` | `/expenses/{expense_id}` | Delete an expense owned by the user | Path: `expense_id` |

---
