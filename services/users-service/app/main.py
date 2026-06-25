from fastapi import FastAPI, HTTPException
from pymongo.errors import DuplicateKeyError

from . import crud, schemas

app = FastAPI(title="Users Service")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/users", response_model=schemas.UserOut, status_code=201)
def create_user(user: schemas.UserCreate):
    try:
        return crud.create_user(user)
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="Email already registered")


@app.get("/users", response_model=list[schemas.UserOut])
def list_users(skip: int = 0, limit: int = 100):
    return crud.get_users(skip, limit)


@app.get("/users/{user_id}", response_model=schemas.UserOut)
def read_user(user_id: str):
    db_user = crud.get_user(user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


@app.delete("/users/{user_id}", status_code=204)
def remove_user(user_id: str):
    if not crud.delete_user(user_id):
        raise HTTPException(status_code=404, detail="User not found")
