from pydantic import BaseModel


class ProductCreate(BaseModel):
    name: str
    price: float
    stock: int = 0


class ProductOut(BaseModel):
    id: str
    name: str
    price: float
    stock: int


class StockUpdate(BaseModel):
    quantity: int
