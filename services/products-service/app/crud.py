from bson import ObjectId
from pymongo import ReturnDocument

from . import schemas
from .database import products_collection


def _serialize(doc: dict) -> dict:
    doc["id"] = str(doc.pop("_id"))
    return doc


def create_product(product: schemas.ProductCreate) -> dict:
    doc = {"name": product.name, "price": product.price, "stock": product.stock}
    result = products_collection.insert_one(doc)
    doc["_id"] = result.inserted_id
    return _serialize(doc)


def get_product(product_id: str) -> dict | None:
    if not ObjectId.is_valid(product_id):
        return None
    doc = products_collection.find_one({"_id": ObjectId(product_id)})
    return _serialize(doc) if doc else None


def get_products(skip: int = 0, limit: int = 100) -> list[dict]:
    docs = products_collection.find().skip(skip).limit(limit)
    return [_serialize(doc) for doc in docs]


def decrement_stock(product_id: str, quantity: int) -> dict | None:
    if not ObjectId.is_valid(product_id):
        return None
    doc = products_collection.find_one_and_update(
        {"_id": ObjectId(product_id), "stock": {"$gte": quantity}},
        {"$inc": {"stock": -quantity}},
        return_document=ReturnDocument.AFTER,
    )
    return _serialize(doc) if doc else None
