from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import SessionLocal
from .. import models, schemas

router = APIRouter(prefix="/staff", tags=["staff"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("", response_model=schemas.StaffOut)
def create_staff(payload: schemas.StaffCreate, db: Session = Depends(get_db)):
    s = models.Staff(name=payload.name, department=payload.department or "", active=payload.active)
    db.add(s)
    db.commit()
    db.refresh(s)
    return s

@router.get("", response_model=list[schemas.StaffOut])
def list_staff(db: Session = Depends(get_db)):
    return db.query(models.Staff).order_by(models.Staff.name).all()

@router.put("/{staff_id}", response_model=schemas.StaffOut)
def update_staff(staff_id: int, payload: schemas.StaffUpdate, db: Session = Depends(get_db)):
    s = db.query(models.Staff).get(staff_id)
    if not s:
        raise HTTPException(status_code=404, detail="Staff not found")
    if payload.name is not None:
        s.name = payload.name
    if payload.department is not None:
        s.department = payload.department
    if payload.active is not None:
        s.active = payload.active
    db.commit()
    db.refresh(s)
    return s

@router.delete("/{staff_id}")
def delete_staff(staff_id: int, db: Session = Depends(get_db)):
    s = db.query(models.Staff).get(staff_id)
    if not s:
        raise HTTPException(status_code=404, detail="Staff not found")
    db.delete(s)
    db.commit()
    return {"ok": True}
