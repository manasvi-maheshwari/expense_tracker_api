from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
import models
from database import engine
from auth import get_db, hash_password, verify_password, create_access_token, get_current_user

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# --- Pydantic Schemas ---
class UserCreate(BaseModel):
    email: str
    password: str = Field(..., min_length=6)

class UserOut(BaseModel):
    id: int
    email: str

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class ExpenseCreate(BaseModel):
    title: str
    amount: float = Field(..., gt=0)
    category: str

class Expense(ExpenseCreate):
    id: int
    owner_id: int

    class Config:
        from_attributes = True

# --- Auth Endpoints ---
@app.post("/signup", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def signup(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(models.UserDB).filter(models.UserDB.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_pw = hash_password(user.password)
    new_user = models.UserDB(email=user.email, hashed_password=hashed_pw)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.UserDB).filter(models.UserDB.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

# --- Protected Expense Endpoints ---
@app.get("/expenses", response_model=list[Expense])
def get_expenses(
    category: str | None = None,
    db: Session = Depends(get_db),
    current_user: models.UserDB = Depends(get_current_user),
):
    query = db.query(models.ExpenseDB).filter(models.ExpenseDB.owner_id == current_user.id)
    if category:
        query = query.filter(models.ExpenseDB.category.ilike(category))
    return query.all()

@app.get("/expenses/summary")
def get_summary(
    db: Session = Depends(get_db),
    current_user: models.UserDB = Depends(get_current_user),
):
    expenses = db.query(models.ExpenseDB).filter(models.ExpenseDB.owner_id == current_user.id).all()
    total_amount = sum(item.amount for item in expenses)
    return {
        "total_expenses": len(expenses),
        "total_amount": total_amount,
    }

@app.post("/expenses", response_model=Expense)
def add_expense(
    expense: ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: models.UserDB = Depends(get_current_user),
):
    new_expense = models.ExpenseDB(**expense.model_dump(), owner_id=current_user.id)
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)
    return new_expense

@app.delete("/expenses/{expense_id}")
def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: models.UserDB = Depends(get_current_user),
):
    expense = (
        db.query(models.ExpenseDB)
        .filter(models.ExpenseDB.id == expense_id, models.ExpenseDB.owner_id == current_user.id)
        .first()
    )
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    db.delete(expense)
    db.commit()
    return {"message": "Expense deleted"}

@app.put("/expenses/{expense_id}", response_model=Expense)
def update_expense(
    expense_id: int,
    updated_expense: ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: models.UserDB = Depends(get_current_user),
):
    expense = (
        db.query(models.ExpenseDB)
        .filter(models.ExpenseDB.id == expense_id, models.ExpenseDB.owner_id == current_user.id)
        .first()
    )
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    for key, value in updated_expense.model_dump().items():
        setattr(expense, key, value)
    db.commit()
    db.refresh(expense)
    return expense