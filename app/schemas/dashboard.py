from pydantic import BaseModel


class DashboardSummaryResponse(BaseModel):
    total_income: float
    total_expense: float
    net: float

