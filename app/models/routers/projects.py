from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List

from app.database import get_session
from app.models.project import Project
from app.models.task import Task
from app.models.schemas.projects import ProjectCreate, ProjectUpdate, ProjectResponse
from app.core.dependencies import get_current_user
from app.models.user import User


# prefix means all routes here start with /projects
router = APIRouter(prefix="/projects", tags=["Projects"])


# HELPER FUNCTION — used by update and delete
def get_project_or_404(project_id: int, session: Session) -> Project:
    # Look for project in database
    project = session.get(Project, project_id)

    # If not found → return 404 error
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with id {project_id} not found."
        )
    return project


def check_owner(project: Project, current_user: User):
    # Check if the logged-in user is the owner of this project
    if project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not the owner of this project."
        )


# 1. CREATE PROJECT
# POST /projects/
@router.post("/", response_model=ProjectResponse, status_code=201)
def create_project(
    project_in: ProjectCreate,             # data user sends in request body
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)  # get logged-in user from token
):
    # Create new Project object
    # owner_id comes from the token — user cannot fake this
    new_project = Project(
        name=project_in.name,
        description=project_in.description,
        owner_id=current_user.id   # automatically set from JWT token
    )

    session.add(new_project)      # queue it for saving
    session.commit()              # save to PostgreSQL
    session.refresh(new_project)  # reload to get auto-generated id and created_at

    return new_project


# 2. LIST ALL MY PROJECTS
# GET /projects/
@router.get("/", response_model=List[ProjectResponse])
def list_projects(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # SQL: SELECT * FROM project WHERE owner_id = current_user.id
    projects = session.exec(
        select(Project).where(Project.owner_id == current_user.id)
    ).all()  # .all() returns a list of all matching rows

    return projects


# 3. GET ONE PROJECT BY ID
# GET /projects/{project_id}
@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: int,   # FastAPI reads this from the URL automatically
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Use helper function — raises 404 if not found
    project = get_project_or_404(project_id, session)

    return project


# 4. UPDATE PROJECT
# PUT /projects/{project_id}
@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int,
    project_in: ProjectUpdate,   # user sends only the fields they want to change
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Find the project (404 if not found)
    project = get_project_or_404(project_id, session)

    # Check ownership (403 if not owner)
    check_owner(project, current_user)

    # Update only the fields that user actually sent
    # exclude_unset=True means — only include fields the user actually sent
    # So if user only sends {"name": "New Name"}, we only update name
    # description and status stay the same
    update_data = project_in.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(project, field, value)
        # setattr(project, "name", "New Name") is same as project.name = "New Name"

    session.add(project)
    session.commit()
    session.refresh(project)

    return project


# 5. DELETE PROJECT
# DELETE /projects/{project_id}
@router.delete("/{project_id}")
def delete_project(
    project_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Find the project (404 if not found)
    project = get_project_or_404(project_id, session)

    # Check ownership (403 if not owner)
    check_owner(project, current_user)

    # Delete the project
    # Because of CASCADE on Task model, all tasks inside are deleted too
    session.delete(project)
    session.commit()

    return {"message": f"Project '{project.name}' deleted successfully."}