from fastapi import FastAPI, HTTPException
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

@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int):
    for item in expenses_db:
        if item.id == expense_id:
            expenses_db.remove(item)
            return {"message": "Expense deleted"}
    raise HTTPException(status_code=404, detail="Expense not found")