from fastapi import FastAPI, HTTPException

from . import crud, schemas

app = FastAPI(title="Products Service")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/products", response_model=schemas.ProductOut, status_code=201)
def create_product(product: schemas.ProductCreate):
    return crud.create_product(product)


@app.get("/products", response_model=list[schemas.ProductOut])
def list_products(skip: int = 0, limit: int = 100):
    return crud.get_products(skip, limit)


@app.get("/products/{product_id}", response_model=schemas.ProductOut)
def read_product(product_id: str):
    db_product = crud.get_product(product_id)
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    return db_product


@app.patch("/products/{product_id}/decrement-stock", response_model=schemas.ProductOut)
def decrement_stock(product_id: str, body: schemas.StockUpdate):
    db_product = crud.decrement_stock(product_id, body.quantity)
    if not db_product:
        raise HTTPException(status_code=409, detail="Insufficient stock or product not found")
    return db_product
