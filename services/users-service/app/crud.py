from datetime import datetime

from bson import ObjectId

from . import schemas
from .database import users_collection


def _serialize(doc: dict) -> dict:
    doc["id"] = str(doc.pop("_id"))
    return doc


def create_user(user: schemas.UserCreate) -> dict:
    doc = {"name": user.name, "email": user.email, "created_at": datetime.utcnow()}
    result = users_collection.insert_one(doc)
    doc["_id"] = result.inserted_id
    return _serialize(doc)


def get_user(user_id: str) -> dict | None:
    if not ObjectId.is_valid(user_id):
        return None
    doc = users_collection.find_one({"_id": ObjectId(user_id)})
    return _serialize(doc) if doc else None


def get_users(skip: int = 0, limit: int = 100) -> list[dict]:
    docs = users_collection.find().skip(skip).limit(limit)
    return [_serialize(doc) for doc in docs]


def delete_user(user_id: str) -> bool:
    if not ObjectId.is_valid(user_id):
        return False
    result = users_collection.delete_one({"_id": ObjectId(user_id)})
    return result.deleted_count > 0
