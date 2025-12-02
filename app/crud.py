from typing import List, Optional

from sqlalchemy.orm import Session
from sqlalchemy import and_

from . import models, schemas
from .security import get_password_hash, verify_password


# ============ User CRUD ============
def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()


def get_user(db: Session, user_id: int) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.id == user_id).first()


def create_user(db: Session, user_in: schemas.UserCreate) -> models.User:
    hashed_pw = get_password_hash(user_in.password)
    db_user = models.User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=hashed_pw,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, username: str, password: str) -> Optional[models.User]:
    user = get_user_by_username(db, username)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user


# ============ Task CRUD (with ownership & filters) ============
def create_task(db: Session, task_in: schemas.TaskCreate, user_id: int) -> models.Task:
    db_task = models.Task(
        title=task_in.title,
        description=task_in.description,
        status=task_in.status,
        priority=task_in.priority,
        due_date=task_in.due_date,
        tags=task_in.tags,
        is_completed=task_in.is_completed,
        user_id=user_id,
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


def get_task(db: Session, task_id: int, user_id: int) -> Optional[models.Task]:
    return db.query(models.Task).filter(
        and_(models.Task.id == task_id, models.Task.user_id == user_id)
    ).first()


def get_tasks(
    db: Session,
    user_id: int,
    status: Optional[str] = None,
    priority: Optional[int] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[models.Task]:
    q = db.query(models.Task).filter(models.Task.user_id == user_id)
    
    if status:
        q = q.filter(models.Task.status == status)
    if priority is not None:
        q = q.filter(models.Task.priority == priority)
    if search:
        q = q.filter(
            (models.Task.title.ilike(f"%{search}%")) |
            (models.Task.description.ilike(f"%{search}%"))
        )
    
    return q.order_by(models.Task.created_at.desc()).offset(skip).limit(limit).all()


def count_tasks(db: Session, user_id: int, status: Optional[str] = None) -> int:
    q = db.query(models.Task).filter(models.Task.user_id == user_id)
    if status:
        q = q.filter(models.Task.status == status)
    return q.count()


def update_task(db: Session, task_id: int, user_id: int, task_in: schemas.TaskUpdate) -> Optional[models.Task]:
    db_task = get_task(db, task_id, user_id)
    if not db_task:
        return None
    data = task_in.dict(exclude_unset=True)
    for field, value in data.items():
        setattr(db_task, field, value)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


def delete_task(db: Session, task_id: int, user_id: int) -> bool:
    db_task = get_task(db, task_id, user_id)
    if not db_task:
        return False
    db.delete(db_task)
    db.commit()
    return True

