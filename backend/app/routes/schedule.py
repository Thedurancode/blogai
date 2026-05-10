"""
CRUD for scheduled post publications.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models import Schedule, Post
from app.schemas import ScheduleCreate, ScheduleUpdate, ScheduleOut, MessageOut

router = APIRouter(prefix="/api/schedules", tags=["schedules"])


@router.get("", response_model=list[ScheduleOut])
def list_schedules(
    status: str = Query(None, pattern=r"^(pending|published|failed|cancelled)$"),
    post_id: str = Query(None),
    db: Session = Depends(get_db),
):
    """List schedules, optionally filtered by status or post."""
    query = db.query(Schedule)
    if status:
        query = query.filter(Schedule.status == status)
    if post_id:
        query = query.filter(Schedule.post_id == post_id)
    return query.order_by(desc(Schedule.scheduled_at)).all()


@router.get("/{schedule_id}", response_model=ScheduleOut)
def get_schedule(schedule_id: str, db: Session = Depends(get_db)):
    """Retrieve a single schedule entry."""
    sched = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not sched:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Schedule not found")
    return sched


@router.post("", response_model=ScheduleOut, status_code=status.HTTP_201_CREATED)
def create_schedule(payload: ScheduleCreate, db: Session = Depends(get_db)):
    """Schedule a post for publication."""
    # Verify the post exists
    post = db.query(Post).filter(Post.id == payload.post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

    sched = Schedule(**payload.model_dump())
    db.add(sched)
    db.commit()
    db.refresh(sched)
    return sched


@router.put("/{schedule_id}", response_model=ScheduleOut)
def update_schedule(schedule_id: str, payload: ScheduleUpdate, db: Session = Depends(get_db)):
    """Update a schedule entry (e.g. reschedule or cancel)."""
    sched = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not sched:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Schedule not found")
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(sched, field, value)
    db.commit()
    db.refresh(sched)
    return sched


@router.delete("/{schedule_id}", response_model=MessageOut)
def delete_schedule(schedule_id: str, db: Session = Depends(get_db)):
    """Delete a schedule entry."""
    sched = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not sched:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Schedule not found")
    db.delete(sched)
    db.commit()
    return MessageOut(detail="Schedule deleted")
