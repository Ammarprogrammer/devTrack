from fastapi import FastAPI
from app.database import create_db_and_tables
from app.models import User, Project, Task, Comment  # must import so SQLModel sees them
from app.models.routers import auth, projects, tasks

app = FastAPI(title="DevTrack API")

# Register routers — this connects /auth/register, /auth/login etc.
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(tasks.router)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.get("/")
def root():
    return {"message": "DevTrack API is running!"}