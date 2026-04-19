
from pydantic import BaseModel, Field
from datetime import datetime

class ExpenseBase(BaseModel):
    amount: float = Field(..., gt=0)
    description: str | None = None
    date: datetime = Field(default_factory=datetime.now)
    category_id: int

class ExpenseCreate(ExpenseBase):
    pass

class ExpenseUpdate(ExpenseBase):
    amount: float | None = Field(None, gt=0)
    description: str | None = None
    date: datetime | None = None
    category_id: int | None = None

class ExpenseResponse(ExpenseBase):
    id: int
    owner_id: int

    class Config:
        from_attributes = True
