from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List, Optional

from app.database import get_session
from app.models.task import Task
from app.models.project import Project
from app.models.comment import Comment
from app.models.user import User
from app.models.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from app.models.schemas.comment import CommentCreate, CommentResponse
from app.core.dependencies import get_current_user


router = APIRouter(tags=["Tasks & Comments"])


# HELPER FUNCTIONS
def get_task_or_404(task_id: int, session: Session) -> Task:
    # Find the task — return 404 if not found
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found."
        )
    return task


def get_project_or_404(project_id: int, session: Session) -> Project:
    # Find the project — return 404 if not found
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with id {project_id} not found."
        )
    return project


def check_task_permission(task: Task, project: Project, current_user: User):
    # For update and delete:
    # ONLY the project owner OR the task assignee can do this
    is_owner = project.owner_id == current_user.id
    is_assignee = task.assignee_id == current_user.id

    if not is_owner and not is_assignee:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the project owner or task assignee can do this."
        )

# CREATE TASK
# POST /projects/{project_id}/tasks/
@router.post(
    "/projects/{project_id}/tasks/",
    response_model=TaskResponse,
    status_code=201
)
def create_task(
    project_id: int,                # comes from URL
    task_in: TaskCreate,            # comes from request body
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Check the project exists
    # (cant create a task in a project that doesnt exist)
    get_project_or_404(project_id, session)

    # Create the task
    new_task = Task(
        title=task_in.title,
        description=task_in.description,
        priority=task_in.priority,
        assignee_id=task_in.assignee_id,
        project_id=project_id,   # from the URL
        status="todo"            # always starts as todo
    )

    session.add(new_task)
    session.commit()
    session.refresh(new_task)

    return new_task


# LIST TASKS (with optional status filter)
# GET /projects/{project_id}/tasks/
# GET /projects/{project_id}/tasks/?status=done
@router.get(
    "/projects/{project_id}/tasks/",
    response_model=List[TaskResponse]
)
def list_tasks(
    project_id: int,
    # Optional query parameter — user can add ?status=done in the URL
    # If they dont add it, status_filter is None and we return all tasks
    status_filter: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Check the project exists
    get_project_or_404(project_id, session)

    # Build the query
    # SQL: SELECT * FROM task WHERE project_id = ?
    query = select(Task).where(Task.project_id == project_id)

    # If user added ?status=done, add that filter too
    # SQL becomes: SELECT * FROM task WHERE project_id = ? AND status = ?
    if status_filter:
        query = query.where(Task.status == status_filter)

    # Run the query
    tasks = session.exec(query).all()

    return tasks


# UPDATE TASK
# PUT /tasks/{task_id}
@router.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task_in: TaskUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Find the task (404 if not found)
    task = get_task_or_404(task_id, session)

    # Find the project this task belongs to
    project = get_project_or_404(task.project_id, session)

    # Check permission — only owner or assignee
    check_task_permission(task, project, current_user)

    # Update only the fields user sent
    update_data = task_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    session.add(task)
    session.commit()
    session.refresh(task)

    return task


# DELETE TASK
# DELETE /tasks/{task_id}
@router.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Find the task (404 if not found)
    task = get_task_or_404(task_id, session)

    # Find the project this task belongs to
    project = get_project_or_404(task.project_id, session)

    # Check permission — only owner or assignee
    check_task_permission(task, project, current_user)

    # Delete the task
    # Because of CASCADE on Comment model, all comments on this task
    # are also automatically deleted
    session.delete(task)
    session.commit()

    return {"message": f"Task '{task.title}' deleted successfully."}


# ADD COMMENT TO A TASK
# POST /tasks/{task_id}/comments/
@router.post(
    "/tasks/{task_id}/comments/",
    response_model=CommentResponse,
    status_code=201
)
def add_comment(
    task_id: int,                   # from URL
    comment_in: CommentCreate,      # from request body
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Check the task exists
    get_task_or_404(task_id, session)

    # Create the comment
    new_comment = Comment(
        task_id=task_id,              # from URL
        author_id=current_user.id,    # from JWT token — cant be faked
        content=comment_in.content
    )

    session.add(new_comment)
    session.commit()
    session.refresh(new_comment)

    return new_comment


# LIST COMMENTS ON A TASK
# GET /tasks/{task_id}/comments/
@router.get(
    "/tasks/{task_id}/comments/",
    response_model=List[CommentResponse]
)
def list_comments(
    task_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # Check the task exists
    get_task_or_404(task_id, session)

    # Get all comments for this task
    # SQL: SELECT * FROM comment WHERE task_id = ?
    # ORDER BY created_at so oldest comments appear first
    comments = session.exec(
        select(Comment)
        .where(Comment.task_id == task_id)
        .order_by(Comment.created_at)
    ).all()

    return comments