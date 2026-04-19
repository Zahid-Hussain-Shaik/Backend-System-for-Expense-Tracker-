
from fastapi import FastAPI
from app.api.v1.routers import auth, expenses, income, categories, dashboard

app = FastAPI(
    title="Expense Tracker API",
    description="API for tracking income and expenses, categorizing transactions, and generating summaries.",
    version="1.0.0",
)

app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(expenses.router, prefix="/expenses", tags=["Expenses"])
app.include_router(income.router, prefix="/income", tags=["Income"])
app.include_router(categories.router, prefix="/categories", tags=["Categories"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])

@app.get("/", tags=["Root"])
async def read_root():
    return {"message": "Welcome to the Expense Tracker API!"}
