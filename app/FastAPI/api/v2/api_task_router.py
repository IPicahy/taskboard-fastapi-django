from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from sqlmodel import Session
from app.FastAPI.controllers.task_controller import (
    get_tasks, get_task_by_id, create_task, update_task, delete_task, assign_or_create_task, complete_task
)
from app.FastAPI.db.session import get_session
from app.FastAPI.models import Users, Tasks
from app.FastAPI.schemas.task_schema import TaskRead, TaskCreate, TaskUpdate, TaskAssignmentRequest
from app.FastAPI.core.security import employee_required, manager_required, admin_required
from datetime import date

task_router = APIRouter(tags=["Задачи (v2)"])

@task_router.get("/tasks", response_model=List[TaskRead], summary="Список задач (v2: пагинация)")
def get_tasks_route(
    status_filter: Optional[str] = None,
    priority: Optional[str] = None,
    assigned_to: Optional[str] = None,
    department_id: Optional[int] = None,
    limit: int = Query(10, ge=1, le=100, description="Максимум записей на странице"),
    offset: int = Query(0, ge=0, description="Смещение для пагинации"),
    session: Session = Depends(get_session),
    current_user: Users = Depends(employee_required)
):
    """
    Эндпоинт для получения списка задач с пагинацией и фильтрацией (API v2).
    """
    all_tasks = get_tasks(session, status_filter, priority, assigned_to, department_id, current_user)
    return all_tasks[offset : offset + limit]

@task_router.get("/tasks/{id_task}", response_model=TaskRead, summary="Просмотр задачи")
def get_task_by_id_route(id_task: int, session: Session = Depends(get_session), current_user: Users = Depends(employee_required)):
    """
    Эндпоинт для просмотра конкретной задачи (API v2).
    """
    return get_task_by_id(id_task, session, current_user)

@task_router.post("/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED, summary="Создать задачу")
def create_task_route(task: TaskCreate, session: Session = Depends(get_session), current_user: Users = Depends(manager_required)):
    """
    Эндпоинт для создания новой задачи (API v2).
    """
    return create_task(task, session, current_user)

@task_router.patch("/tasks/{id_task}", response_model=TaskRead, summary="Частичное обновление задачи (v2: PATCH)")
def patch_task_route(id_task: int, task_update: TaskUpdate, session: Session = Depends(get_session), current_user: Users = Depends(manager_required)):
    """
    Эндпоинт для частичного обновления задачи (API v2).
    
    Обновляются только явно переданные поля. Контроллер использует exclude_unset=True.
    """
    return update_task(id_task, task_update, session, current_user)

@task_router.put("/tasks/{id_task}", response_model=TaskRead, summary="Полное обновление задачи")
def update_task_route(id_task: int, task_update: TaskUpdate, session: Session = Depends(get_session), current_user: Users = Depends(manager_required)):
    """
    Эндпоинт для полного обновления задачи (API v2).
    """
    return update_task(id_task, task_update, session, current_user)

@task_router.delete("/tasks/{id_task}", status_code=status.HTTP_204_NO_CONTENT, summary="Удалить задачу")
def delete_task_route(id_task: int, session: Session = Depends(get_session), current_user: Users = Depends(admin_required)):
    """
    Эндпоинт для удаления задачи (API v2).
    """
    delete_task(id_task, session, current_user)

@task_router.post("/tasks/assign", response_model=TaskRead, summary="Назначить или создать задачу")
def assign_or_create_task_route(
    request: TaskAssignmentRequest,
    session: Session = Depends(get_session),
    current_user: Users = Depends(manager_required)
):
    """
    Эндпоинт для назначения задачи сотруднику (API v2).
    """
    # Fallback to v1 approach since controller only takes task_id and user_login
    if request.id_task:
        assign_or_create_task(
            id_task=request.id_task, assigned_to=request.assigned_to,
            title=request.title, description=request.description,
            status=request.status, priority=request.priority,
            deadline=request.deadline, department_id=request.department_id,
            session=session, current_user=current_user
        )
        return get_task_by_id(request.id_task, session, current_user)
    else:
        task_data = TaskCreate(
            title=request.title, description=request.description,
            status=request.status or "новая", priority=request.priority or "средняя",
            deadline=request.deadline, department_id=request.department_id,
            assigned_to_logins=[request.assigned_to] if request.assigned_to else []
        )
        return create_task(task_data, session, current_user)

@task_router.post("/tasks/{id_task}/complete", response_model=TaskRead, summary="Отметить задачу выполненной")
def complete_task_route(id_task: int, session: Session = Depends(get_session), current_user: Users = Depends(employee_required)):
    """
    Эндпоинт для перевода задачи в статус "завершена" (API v2).
    """
    return complete_task(id_task, session, current_user)