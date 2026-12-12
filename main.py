from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Expense(BaseModel):
    id: int
    title: str
    amount: float
    category: str

expenses_db = []

@app.get("/expenses")
def get_expenses():
    return expenses_db

@app.post("/expenses")
def add_expense(expense: Expense):
    expenses_db.append(expense)
    return expense