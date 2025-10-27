from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
import datetime
from ..models import Staff, Meeting, Assignment

def times_overlap(a_start, a_end, b_start, b_end) -> bool:
    return (a_start < b_end) and (b_start < a_end)

def get_staff_loads(db: Session, up_to_date: Optional[datetime.date] = None) -> dict[int, int]:
    q = db.query(Assignment.staff_id, func.count(Assignment.id))
    if up_to_date:
        q = q.join(Meeting, Meeting.id == Assignment.meeting_id).filter(Meeting.date <= up_to_date)
    q = q.group_by(Assignment.staff_id).all()
    return {sid: cnt for sid, cnt in q}

def staff_busy_intervals(db: Session, target_date: datetime.date) -> dict[int, list[tuple]]:
    rows = (
        db.query(Assignment.staff_id, Meeting.start_time, Meeting.end_time)
        .join(Meeting, Meeting.id == Assignment.meeting_id)
        .filter(Meeting.date == target_date)
        .all()
    )
    busy = {}
    for sid, st, et in rows:
        busy.setdefault(sid, []).append((st, et))
    return busy

def fair_random_assignment(db: Session, date_from: Optional[datetime.date], date_to: Optional[datetime.date]) -> list[Assignment]:
    today = datetime.date.today()
    q = db.query(Meeting).outerjoin(Assignment).filter(Assignment.id.is_(None))
    if date_from:
        q = q.filter(Meeting.date >= date_from)
    else:
        q = q.filter(Meeting.date >= today)
    if date_to:
        q = q.filter(Meeting.date <= date_to)
    meetings = q.order_by(Meeting.date, Meeting.start_time).all()
    if not meetings:
        return []

    staff = db.query(Staff).filter(Staff.active == True).order_by(Staff.id).all()
    if not staff:
        return []

    loads = get_staff_loads(db, up_to_date=date_from or today)
    load_map = {s.id: loads.get(s.id, 0) for s in staff}

    created = []
    for m in meetings:
        busy = staff_busy_intervals(db, m.date)
        import random
        random_order = list(staff)
        random.shuffle(random_order)
        random_order.sort(key=lambda s: (load_map.get(s.id, 0), s.id))

        chosen = None
        for s in random_order:
          intervals = busy.get(s.id, [])
          conflict = any(times_overlap(m.start_time, m.end_time, st, et) for st, et in intervals)
          if conflict:
              continue
          chosen = s
          break

        if chosen is None:
          chosen = min(staff, key=lambda s: (load_map.get(s.id, 0), s.id))

        ass = Assignment(meeting_id=m.id, staff_id=chosen.id)
        db.add(ass)
        db.flush()
        load_map[chosen.id] = load_map.get(chosen.id, 0) + 1
        busy.setdefault(chosen.id, []).append((m.start_time, m.end_time))
        created.append(ass)

    db.commit()
    return created
