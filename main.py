import json
from fastapi import FastAPI,Depends
from tasks import *
from models import User
from redis_client import redis_client
from sqlalchemy.orm import Session
from models import get_db,Base,engine

app = FastAPI()


items = []

@app.get("/")
def read_root():
    return {'Good':'nice'}

import time

@app.get("/get_info/{a}/{b}")
def get_info(a: int, b: int):

    cache_key = f"sum:{a}:{b}"

    cached = redis_client.get(cache_key)

    if cached:
        print("CACHE HIT")
        return json.loads(cached)

    print("CACHE MISS")
    time.sleep(5)

    result = {"res": a + b}

    redis_client.setex(
        cache_key,
        60,
        json.dumps(result)
    )

    return result

@app.post('/create_item')
def create_item(item:dict):
    items.append(item)
    return item

@app.get('/get_items')
def get_items():
    return items


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


@app.post("/users")
def create_user(name: str, db: Session = Depends(get_db)):
    user = User(name=name)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "name": user.name}


@app.get("/users")
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return [{"id": u.id, "name": u.name} for u in users]

