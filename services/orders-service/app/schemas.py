from datetime import datetime

from pydantic import BaseModel


class OrderCreate(BaseModel):
    user_id: str
    product_id: str
    quantity: int = 1


class OrderOut(BaseModel):
    id: str
    user_id: str
    product_id: str
    quantity: int
    total_price: float
    status: str
    created_at: datetime
