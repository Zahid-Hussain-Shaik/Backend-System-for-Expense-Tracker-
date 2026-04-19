
from pydantic import BaseModel, Field
from datetime import datetime

class IncomeBase(BaseModel):
    amount: float = Field(..., gt=0)
    description: str | None = None
    date: datetime = Field(default_factory=datetime.now)
    category_id: int

class IncomeCreate(IncomeBase):
    pass

class IncomeUpdate(IncomeBase):
    amount: float | None = Field(None, gt=0)
    description: str | None = None
    date: datetime | None = None
    category_id: int | None = None

class IncomeResponse(IncomeBase):
    id: int
    owner_id: int

    class Config:
        from_attributes = True
