from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import SessionLocal
from .. import models, schemas

router = APIRouter(prefix="/meetings", tags=["meetings"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("", response_model=schemas.MeetingOut)
def create_meeting(payload: schemas.MeetingCreate, db: Session = Depends(get_db)):
    room = db.query(models.Room).get(payload.room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    m = models.Meeting(
        title=payload.title,
        date=payload.date,
        start_time=payload.start_time,
        end_time=payload.end_time,
        room_id=payload.room_id,
    )
    db.add(m)
    db.commit()
    db.refresh(m)
    return m

@router.get("", response_model=list[schemas.MeetingRow])
def list_meetings(db: Session = Depends(get_db)):
    rows = (
        db.query(models.Meeting, models.Room)
        .join(models.Room, models.Room.id == models.Meeting.room_id)
        .order_by(models.Meeting.date, models.Meeting.start_time)
        .all()
    )
    out = []
    for m, r in rows:
        out.append(
            schemas.MeetingRow(
                id=m.id,
                title=m.title,
                date=m.date,
                start_time=m.start_time,
                end_time=m.end_time,
                room_id=r.id,
                room_name=r.name,
                room_floor=r.floor,
                room_section=r.section,
            )
        )
    return out

@router.put("/{meeting_id}", response_model=schemas.MeetingOut)
def update_meeting(meeting_id: int, payload: schemas.MeetingUpdate, db: Session = Depends(get_db)):
    m = db.query(models.Meeting).get(meeting_id)
    if not m:
        raise HTTPException(status_code=404, detail="Meeting not found")
    # ตรวจว่าห้องมีจริง หากขอเปลี่ยนห้อง
    if payload.room_id is not None:
        room = db.query(models.Room).get(payload.room_id)
        if not room:
            raise HTTPException(status_code=404, detail="Room not found")

    if payload.title is not None:       m.title = payload.title
    if payload.date is not None:        m.date = payload.date
    if payload.start_time is not None:  m.start_time = payload.start_time
    if payload.end_time is not None:    m.end_time = payload.end_time
    if payload.room_id is not None:     m.room_id = payload.room_id

    db.commit(); db.refresh(m)
    return m

@router.delete("/{meeting_id}")
def delete_meeting(meeting_id: int, db: Session = Depends(get_db)):
    m = db.query(models.Meeting).get(meeting_id)
    if not m:
        raise HTTPException(status_code=404, detail="Meeting not found")
    db.delete(m)
    db.commit()
    return {"ok": True}
