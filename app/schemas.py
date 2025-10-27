from pydantic import BaseModel
from typing import Optional
import datetime

class StaffCreate(BaseModel):
    name: str
    department: Optional[str] = ""
    active: bool = True

class StaffUpdate(BaseModel):
    name: Optional[str] = None
    department: Optional[str] = None
    active: Optional[bool] = None

class StaffOut(BaseModel):
    id: int
    name: str
    department: str
    active: bool
    class Config:
        from_attributes = True

class RoomCreate(BaseModel):
    name: str
    floor: Optional[str] = ""
    section: Optional[str] = ""

class RoomUpdate(BaseModel):
    name: Optional[str] = None
    floor: Optional[str] = None
    section: Optional[str] = None

class RoomOut(BaseModel):
    id: int
    name: str
    floor: str
    section: str
    class Config:
        from_attributes = True

class MeetingCreate(BaseModel):
    title: str
    date: datetime.date
    start_time: datetime.time
    end_time: datetime.time
    room_id: int

class MeetingUpdate(BaseModel):
    title: Optional[str] = None
    date: Optional[datetime.date] = None
    start_time: Optional[datetime.time] = None
    end_time: Optional[datetime.time] = None
    room_id: Optional[int] = None

class MeetingOut(BaseModel):
    id: int
    title: str
    date: datetime.date
    start_time: datetime.time
    end_time: datetime.time
    room_id: int
    class Config:
        from_attributes = True

class MeetingRow(BaseModel):
    id: int
    title: str
    date: datetime.date
    start_time: datetime.time
    end_time: datetime.time
    room_id: int
    room_name: str
    room_floor: str
    room_section: str

class AssignmentOut(BaseModel):
    meeting_id: int
    meeting_title: str
    date: datetime.date
    start_time: datetime.time
    end_time: datetime.time
    room_name: str
    room_floor: str
    staff_id: int
    staff_name: str

class RunParams(BaseModel):
    date_from: Optional[datetime.date] = None
    date_to: Optional[datetime.date] = None
