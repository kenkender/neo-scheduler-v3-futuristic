from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import datetime
from typing import Optional
from ..database import SessionLocal
from .. import models, schemas
from ..services.assignment import fair_random_assignment

router = APIRouter(prefix="/assignments", tags=["assignments"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("", response_model=list[schemas.AssignmentOut])
def list_assignments(date_from: Optional[datetime.date] = None, date_to: Optional[datetime.date] = None, db: Session = Depends(get_db)):
    q = (
        db.query(models.Assignment, models.Meeting, models.Room, models.Staff)
        .join(models.Meeting, models.Meeting.id == models.Assignment.meeting_id)
        .join(models.Room, models.Room.id == models.Meeting.room_id)
        .join(models.Staff, models.Staff.id == models.Assignment.staff_id)
    )
    if date_from:
        q = q.filter(models.Meeting.date >= date_from)
    if date_to:
        q = q.filter(models.Meeting.date <= date_to)
    rows = q.order_by(models.Meeting.date, models.Meeting.start_time, models.Room.name).all()
    out = []
    for a, m, r, s in rows:
        out.append(schemas.AssignmentOut(
            meeting_id=m.id,
            meeting_title=m.title,
            date=m.date,
            start_time=m.start_time,
            end_time=m.end_time,
            room_name=r.name,
            room_floor=r.floor,
            staff_id=s.id,
            staff_name=s.name,
        ))
    return out

@router.post("/run", response_model=list[schemas.AssignmentOut])
def run_assignments(params: schemas.RunParams, db: Session = Depends(get_db)):
    created = fair_random_assignment(db, params.date_from, params.date_to)
    if not created:
        return []
    created_ids = [a.id for a in created]
    rows = (
        db.query(models.Assignment, models.Meeting, models.Room, models.Staff)
        .join(models.Meeting, models.Meeting.id == models.Assignment.meeting_id)
        .join(models.Room, models.Room.id == models.Meeting.room_id)
        .join(models.Staff, models.Staff.id == models.Assignment.staff_id)
        .filter(models.Assignment.id.in_(created_ids))
        .order_by(models.Meeting.date, models.Meeting.start_time)
        .all()
    )
    out = []
    for a, m, r, s in rows:
        out.append(schemas.AssignmentOut(
            meeting_id=m.id,
            meeting_title=m.title,
            date=m.date,
            start_time=m.start_time,
            end_time=m.end_time,
            room_name=r.name,
            room_floor=r.floor,
            staff_id=s.id,
            staff_name=s.name,
        ))
    return out
