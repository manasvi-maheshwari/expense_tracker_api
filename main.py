from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

class Expense(BaseModel):
    id: int
    title: str
    amount: float = Field(..., gt=0)
    category: str

expenses_db = []

@app.get("/expenses")
def get_expenses(category: str | None =  None):
    if category:
        return [item for item in expenses_db if item.category.lower() == category.lower()]
    return expenses_db

@app.get("/expenses/summary")
def get_summary():
    total_amount = sum(item.amount for item in expenses_db)
    return {
        "total_expenses": len(expenses_db),
        "total_amount": total_amount
    }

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

@app.put("/expenses/{expense_id}")
def update_expense(expense_id: int, updated_expense: Expense):
    for index, item in enumerate(expenses_db):
        if item.id == expense_id:
            expenses_db[index] = updated_expense
            return updated_expense
    raise HTTPException(status_code=404, detail="Expense not found")    