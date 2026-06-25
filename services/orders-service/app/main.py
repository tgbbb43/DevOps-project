import os

import httpx
from fastapi import FastAPI, HTTPException

from . import crud, schemas

app = FastAPI(title="Orders Service")

USERS_SERVICE_URL = os.getenv("USERS_SERVICE_URL", "http://localhost:8001")
PRODUCTS_SERVICE_URL = os.getenv("PRODUCTS_SERVICE_URL", "http://localhost:8002")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/orders", response_model=schemas.OrderOut, status_code=201)
def create_order(order: schemas.OrderCreate):
    with httpx.Client(timeout=5.0) as client:
        user_resp = client.get(f"{USERS_SERVICE_URL}/users/{order.user_id}")
        if user_resp.status_code == 404:
            raise HTTPException(status_code=404, detail="User not found")
        user_resp.raise_for_status()

        product_resp = client.get(f"{PRODUCTS_SERVICE_URL}/products/{order.product_id}")
        if product_resp.status_code == 404:
            raise HTTPException(status_code=404, detail="Product not found")
        product_resp.raise_for_status()
        product = product_resp.json()

        if product["stock"] < order.quantity:
            raise HTTPException(status_code=409, detail="Insufficient stock")

        decrement_resp = client.patch(
            f"{PRODUCTS_SERVICE_URL}/products/{order.product_id}/decrement-stock",
            json={"quantity": order.quantity},
        )
        if decrement_resp.status_code != 200:
            raise HTTPException(status_code=409, detail="Failed to reserve stock")

    total_price = product["price"] * order.quantity
    return crud.create_order(order, total_price)


@app.get("/orders", response_model=list[schemas.OrderOut])
def list_orders(skip: int = 0, limit: int = 100):
    return crud.get_orders(skip, limit)


@app.get("/orders/{order_id}", response_model=schemas.OrderOut)
def read_order(order_id: str):
    db_order = crud.get_order(order_id)
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    return db_order
