from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import SessionLocal
from .. import models, schemas

router = APIRouter(prefix="/rooms", tags=["rooms"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("", response_model=schemas.RoomOut)
def create_room(payload: schemas.RoomCreate, db: Session = Depends(get_db)):
    exists = db.query(models.Room).filter(models.Room.name == payload.name).first()
    if exists:
        raise HTTPException(status_code=400, detail="Room name already exists")
    r = models.Room(name=payload.name, floor=payload.floor or "", section=payload.section or "")
    db.add(r)
    db.commit()
    db.refresh(r)
    return r

@router.get("", response_model=list[schemas.RoomOut])
def list_rooms(db: Session = Depends(get_db)):
    return db.query(models.Room).order_by(models.Room.name).all()

@router.put("/{room_id}", response_model=schemas.RoomOut)
def update_room(room_id: int, payload: schemas.RoomUpdate, db: Session = Depends(get_db)):
    r = db.query(models.Room).get(room_id)
    if not r:
        raise HTTPException(status_code=404, detail="Room not found")
    if payload.name is not None:
        dup = db.query(models.Room).filter(models.Room.name == payload.name, models.Room.id != room_id).first()
        if dup:
            raise HTTPException(status_code=400, detail="Room name already exists")
        r.name = payload.name
    if payload.floor is not None:
        r.floor = payload.floor
    if payload.section is not None:
        r.section = payload.section
    db.commit()
    db.refresh(r)
    return r
