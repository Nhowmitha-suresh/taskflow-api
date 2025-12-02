from datetime import timedelta
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Depends, status, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import init_db, get_db
from .security import create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from .deps import get_current_user


app = FastAPI(
    title="Task Manager API with Auth",
    version="2.0",
    description="A RESTful Task Manager API with JWT authentication, filtering, and search."
)

# Enable CORS for local development and admin panel
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    """Health check / root endpoint. Admin panel at /admin"""
    return {
        "message": "Task Manager API",
        "version": "2.0",
        "docs": "/docs",
        "admin": "/admin",
        "status": "running"
    }


@app.get("/admin")
def admin():
    """Serve the admin panel HTML."""
    import os
    admin_path = os.path.join(os.path.dirname(__file__), "..", "admin.html")
    if os.path.exists(admin_path):
        return FileResponse(admin_path, media_type="text/html")
    return {"error": "Admin panel not found"}


@app.on_event("startup")
def on_startup() -> None:
    """Initialize DB tables in dev; for production use migrations."""
    try:
        init_db()
    except Exception:
        pass


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Return structured 400 for validation errors."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"error": "validation_error", "details": exc.errors()},
    )


# ============ Authentication Endpoints ============
@app.post("/api/v1/auth/register", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    """Register a new user.
    
    - username: 3-50 characters, unique
    - email: valid email, unique
    - password: minimum 8 characters
    """
    existing_user = crud.get_user_by_username(db, user_in.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    existing_email = crud.get_user_by_email(db, user_in.email)
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    user = crud.create_user(db, user_in)
    return user


@app.post("/api/v1/auth/login", response_model=schemas.Token)
def login(user_in: schemas.UserLogin, db: Session = Depends(get_db)):
    """Login with username and password.
    
    Returns a JWT access token valid for 30 minutes.
    """
    user = crud.authenticate_user(db, user_in.username, user_in.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/api/v1/auth/me", response_model=schemas.UserOut)
def get_me(current_user: models.User = Depends(get_current_user)):
    """Get current authenticated user info."""
    return current_user


# ============ Task Endpoints (Protected) ============
@app.post("/api/v1/tasks", response_model=schemas.TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    task_in: schemas.TaskCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new Task for the authenticated user.
    
    - title: Required, 5-200 characters
    - description: Optional, max 1000 chars
    - status: "pending", "in-progress", or "completed"
    - priority: 1 (High) to 5 (Low)
    - due_date: Optional ISO datetime
    - tags: Optional list of tag strings
    """
    task = crud.create_task(db, task_in, user_id=current_user.id)
    return task


@app.get("/api/v1/tasks", response_model=List[schemas.TaskOut])
def list_tasks(
    status: Optional[str] = None,
    priority: Optional[int] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve tasks for the authenticated user.
    
    Query parameters:
    - status: filter by "pending", "in-progress", or "completed"
    - priority: filter by priority level (1-5)
    - search: search in title and description
    - skip: pagination offset
    - limit: max items per page (default 100)
    """
    tasks = crud.get_tasks(
        db,
        user_id=current_user.id,
        status=status,
        priority=priority,
        search=search,
        skip=skip,
        limit=limit
    )
    return tasks


@app.get("/api/v1/tasks/count", response_model=dict)
def count_tasks(
    status: Optional[str] = None,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get count of tasks for the authenticated user."""
    count = crud.count_tasks(db, user_id=current_user.id, status=status)
    return {"count": count, "status": status or "all"}


@app.get("/api/v1/tasks/{task_id}", response_model=schemas.TaskOut)
def get_task(
    task_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieve a specific task by ID."""
    task = crud.get_task(db, task_id, user_id=current_user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.put("/api/v1/tasks/{task_id}", response_model=schemas.TaskOut)
def update_task(
    task_id: int,
    task_in: schemas.TaskUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Fully update (replace) an existing Task."""
    existing = crud.get_task(db, task_id, user_id=current_user.id)
    if not existing:
        raise HTTPException(status_code=404, detail="Task not found")
    updated = crud.update_task(db, task_id, current_user.id, task_in)
    if not updated:
        raise HTTPException(status_code=404, detail="Task not found")
    return updated


@app.delete("/api/v1/tasks/{task_id}", status_code=status.HTTP_200_OK)
def delete_task(
    task_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a Task."""
    ok = crud.delete_task(db, task_id, user_id=current_user.id)
    if not ok:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"ok": True}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
