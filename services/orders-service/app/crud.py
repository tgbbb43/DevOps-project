from datetime import datetime

from bson import ObjectId

from . import schemas
from .database import orders_collection


def _serialize(doc: dict) -> dict:
    doc["id"] = str(doc.pop("_id"))
    return doc


def create_order(order: schemas.OrderCreate, total_price: float) -> dict:
    doc = {
        "user_id": order.user_id,
        "product_id": order.product_id,
        "quantity": order.quantity,
        "total_price": total_price,
        "status": "confirmed",
        "created_at": datetime.utcnow(),
    }
    result = orders_collection.insert_one(doc)
    doc["_id"] = result.inserted_id
    return _serialize(doc)


def get_order(order_id: str) -> dict | None:
    if not ObjectId.is_valid(order_id):
        return None
    doc = orders_collection.find_one({"_id": ObjectId(order_id)})
    return _serialize(doc) if doc else None


def get_orders(skip: int = 0, limit: int = 100) -> list[dict]:
    docs = orders_collection.find().skip(skip).limit(limit)
    return [_serialize(doc) for doc in docs]
