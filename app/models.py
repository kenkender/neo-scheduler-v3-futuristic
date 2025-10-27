from sqlalchemy import Integer, String, Boolean, ForeignKey, Date, Time, DateTime, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base
import datetime

class Staff(Base):
    __tablename__ = "staff"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, index=True)
    department: Mapped[str] = mapped_column(String, default="")
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    assignments = relationship("Assignment", back_populates="staff")

class Room(Base):
    __tablename__ = "rooms"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, unique=True, index=True)
    floor: Mapped[str] = mapped_column(String, default="")
    section: Mapped[str] = mapped_column(String, default="")
    meetings = relationship("Meeting", back_populates="room")

class Meeting(Base):
    __tablename__ = "meetings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String, index=True)
    date: Mapped[datetime.date] = mapped_column(Date, index=True)
    start_time: Mapped[datetime.time] = mapped_column(Time)
    end_time: Mapped[datetime.time] = mapped_column(Time)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    room = relationship("Room", back_populates="meetings")
    assignments = relationship("Assignment", back_populates="meeting")
    __table_args__ = (
        Index("ix_meeting_room_date_time", "room_id", "date", "start_time", "end_time"),
    )

class Assignment(Base):
    __tablename__ = "assignments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    meeting_id: Mapped[int] = mapped_column(ForeignKey("meetings.id"), index=True)
    staff_id: Mapped[int] = mapped_column(ForeignKey("staff.id"), index=True)
    assigned_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)
    meeting = relationship("Meeting", back_populates="assignments")
    staff = relationship("Staff", back_populates="assignments")
    __table_args__ = (
        UniqueConstraint("meeting_id", name="uq_meeting_one_assignment"),
        Index("ix_staff_meeting", "staff_id", "meeting_id"),
    )
