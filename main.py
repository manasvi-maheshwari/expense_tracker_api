from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
import models
from database import engine, SessionLocal

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ExpenseCreate(BaseModel):
    title: str
    amount: float = Field(..., gt=0)
    category: str

class Expense(ExpenseCreate):
    id: int

    class Config:
        from_attributes = True

@app.get("/expenses", response_model=list[Expense])
def get_expenses(category: str | None =  None, db: Session = Depends(get_db)):
    query = db.query(models.ExpenseDB)
    if category:
        query = query.filter(models.ExpenseDB.category.ilike(category))
    return query.all()

@app.get("/expenses/summary")
def get_summary(db: Session = Depends(get_db)):
    expenses = db.query(models.ExpenseDB).all()
    total_amount = sum(item.amount for item in expenses)
    return {
        "total_expenses": len(expenses),
        "total_amount": total_amount
    }

@app.post("/expenses", response_model=Expense)
def add_expense(expense: ExpenseCreate, db: Session = Depends(get_db)):
    new_expense = models.ExpenseDB(**expense.model_dump())
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)
    return new_expense

@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    expense = db.query(models.ExpenseDB).filter(models.ExpenseDB.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    db.delete(expense)
    db.commit()
    return {"message": "Expense deleted"}

@app.put("/expenses/{expense_id}", response_model=Expense)
def update_expense(expense_id: int, updated_expense: ExpenseCreate, db: Session = Depends(get_db)):
    expense = db.query(models.ExpenseDB).filter(models.ExpenseDB.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    for key, value in updated_expense.model_dump().items():
        setattr(expense, key, value)
    db.commit()
    db.refresh(expense)
    return expense