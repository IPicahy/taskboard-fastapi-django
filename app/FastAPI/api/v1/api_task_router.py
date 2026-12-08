from fastapi import APIRouter, Depends, HTTPException, status, Body
from typing import List, Optional
from sqlmodel import Session, select
from app.FastAPI.controllers.task_controller import (
    get_tasks, get_task_by_id, create_task, update_task, delete_task, assign_or_create_task, complete_task, get_task_history
)
from app.FastAPI.db.session import get_session
from app.FastAPI.models import Users, Tasks
from app.FastAPI.schemas.task_schema import TaskRead, TaskCreate, TaskUpdate, TaskAssignmentRequest
from app.FastAPI.core.security import employee_required, manager_required, admin_required
from datetime import date

from pydantic import BaseModel
from fastapi import UploadFile, File
import shutil
import os

from fastapi import UploadFile, File, Response
import urllib.parse

task_router = APIRouter(tags=["Задачи"])

@task_router.get("/tasks", response_model=List[TaskRead], summary="Получить список задач")
def get_tasks_route(
    status_filter: str = None,
    priority: str = None,
    assigned_to: str = None,
    department_id: int = None,
    search: str = None,
    session: Session = Depends(get_session),
    current_user: Users = Depends(employee_required)
):
    """
    Эндпоинт для получения списка задач с поддержкой фильтрации и поиска.
    
    Доступен всем сотрудникам. Выдача ограничивается ролью:
    сотрудник видит только свои задачи, менеджер — задачи отдела.
    """
    return get_tasks(session, status_filter, priority, assigned_to, department_id, current_user, search)

@task_router.get("/tasks/{id_task}", response_model=TaskRead, summary="Получить информацию о задаче")
def get_task_by_id_route(id_task: int, session: Session = Depends(get_session), current_user: Users = Depends(employee_required)):
    """
    Эндпоинт для получения подробной информации о конкретной задаче (включая комментарии и файлы).
    """
    return get_task_by_id(id_task, session, current_user)

@task_router.post("/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED, summary="Создать новую задачу")
def create_task_route(task: TaskCreate, session: Session = Depends(get_session), current_user: Users = Depends(manager_required)):
    """
    Эндпоинт для создания новой задачи.
    Доступен менеджерам и администраторам.
    """
    return create_task(task, session, current_user)

@task_router.put("/tasks/{id_task}", response_model=TaskRead, summary="Обновить информацию о задаче")
def update_task_route(id_task: int, task_update: TaskUpdate, session: Session = Depends(get_session), current_user: Users = Depends(employee_required)):
    """
    Эндпоинт для обновления данных существующей задачи и переназначения исполнителей.
    Сотрудник может менять только статус своей задачи. Менеджер/админ — любые поля.
    """
    return update_task(id_task, task_update, session, current_user)

@task_router.delete("/tasks/{id_task}", status_code=status.HTTP_204_NO_CONTENT, summary="Удалить задачу")
def delete_task_route(id_task: int, session: Session = Depends(get_session), current_user: Users = Depends(admin_required)):
    """
    Эндпоинт для безвозвратного удаления задачи. Доступен только администраторам.
    """
    delete_task(id_task, session, current_user)

@task_router.post("/tasks/assign", response_model=TaskRead, summary="Назначить задачу сотруднику")
def assign_or_create_task_route(
    request: TaskAssignmentRequest,
    session: Session = Depends(get_session),
    current_user: Users = Depends(manager_required)
):
    """
    Назначить задачу сотруднику.
    - Если передан `id_task`, то назначает существующую задачу.
    - Если `id_task` не передан, но переданы `title` и `assigned_to`, то создает новую задачу и назначает её.
    Только для менеджеров и админов.
    """
    if request.id_task:
        assign_or_create_task(task_id=request.id_task, user_login=request.assigned_to, session=session, current_user=current_user)
        from app.FastAPI.controllers.task_controller import get_task_by_id
        return get_task_by_id(request.id_task, session, current_user)
    else:
        # Fallback: Если ID задачи не передан, то создаем новую
        from app.FastAPI.schemas.task_schema import TaskCreate
        task_data = TaskCreate(
            title=request.title, description=request.description,
            status=request.status or "новая", priority=request.priority or "средняя",
            deadline=request.deadline, department_id=request.department_id,
            assigned_to_logins=[request.assigned_to] if request.assigned_to else []
        )
        return create_task(task_data, session, current_user)

@task_router.post("/tasks/{id_task}/complete", response_model=TaskRead, summary="Отметить задачу как выполненную")
def complete_task_route(id_task: int, session: Session = Depends(get_session), current_user: Users = Depends(employee_required)):
    """
    Эндпоинт для быстрой отметки задачи как завершенной.
    """
    return complete_task(id_task, session, current_user)

@task_router.get("/tasks/{id_task}/history", summary="Получить историю задачи")
def get_task_history_route(id_task: int, session: Session = Depends(get_session), current_user: Users = Depends(employee_required)):
    """
    Эндпоинт для извлечения истории изменений (аудита) задачи.
    """
    return get_task_history(id_task, session)


class CommentCreate(BaseModel):
    content: str


@task_router.post("/tasks/{id_task}/comments", summary="Добавить комментарий")
def add_comment_route(id_task: int, comment: CommentCreate, session: Session = Depends(get_session),
                      current_user: Users = Depends(employee_required)):
    """
    Эндпоинт для добавления текстового комментария к задаче.
    """
    from app.FastAPI.models import TaskComment
    new_comment = TaskComment(
        task_id=id_task,
        user_login=current_user.login,
        content=comment.content
    )
    session.add(new_comment)
    session.commit()
    return {"status": "success"}


@task_router.post("/tasks/{id_task}/toggle-pin", summary="Закрепить/открепить задачу")
def toggle_pin_task_route(id_task: int, target_user_login: str = None, session: Session = Depends(get_session),
                          current_user: Users = Depends(employee_required)):
    """
    Эндпоинт для переключения статуса 'закреплена' у задачи.
    Пользователь может закрепить задачу для себя, а менеджер - для подчиненных.
    """
    from app.FastAPI.models import PinnedTask, Tasks
    task = session.get(Tasks, id_task)
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")

    user_to_pin = target_user_login if target_user_login else current_user.login

    # Если пытаемся закрепить для другого пользователя, проверяем права
    if user_to_pin != current_user.login and current_user.role not in ["manager", "admin"]:
        raise HTTPException(status_code=403, detail="Только менеджеры могут закреплять задачи для других сотрудников")

    from sqlmodel import select
    from app.FastAPI.models import TaskAssignment
    
    if user_to_pin == "all_assignees":
        assignments = session.exec(select(TaskAssignment).where(TaskAssignment.task_id == id_task)).all()
        for assignment in assignments:
            existing = session.exec(
                select(PinnedTask).where(PinnedTask.task_id == id_task, PinnedTask.user_login == assignment.user_login)
            ).first()
            if not existing:
                new_pin = PinnedTask(task_id=id_task, user_login=assignment.user_login)
                session.add(new_pin)
        session.commit()
        return {"status": "success", "is_pinned": True}

    if user_to_pin == "unpin_all_assignees":
        if current_user.role not in ["manager", "admin"]:
            raise HTTPException(status_code=403, detail="Только менеджеры могут откреплять задачи для всех")
        
        assignments = session.exec(select(TaskAssignment).where(TaskAssignment.task_id == id_task)).all()
        for assignment in assignments:
            existing = session.exec(
                select(PinnedTask).where(PinnedTask.task_id == id_task, PinnedTask.user_login == assignment.user_login)
            ).first()
            if existing:
                session.delete(existing)
        session.commit()
        return {"status": "success", "is_pinned": False}

    from sqlmodel import select
    existing = session.exec(
        select(PinnedTask).where(PinnedTask.task_id == id_task, PinnedTask.user_login == user_to_pin)
    ).first()

    if existing:
        session.delete(existing)
        is_pinned = False
    else:
        new_pin = PinnedTask(task_id=id_task, user_login=user_to_pin)
        session.add(new_pin)
        is_pinned = True

    session.commit()
    return {"status": "success", "is_pinned": is_pinned}

@task_router.post("/comments/{comment_id}/toggle-pin", summary="Закрепить/открепить комментарий")
def toggle_pin_comment_route(comment_id: int, session: Session = Depends(get_session),
                             current_user: Users = Depends(manager_required)):
    """
    Эндпоинт для закрепления важного комментария наверху ленты.
    """
    # Только менеджеры или админы могут закреплять комментарии
    from app.FastAPI.models import TaskComment
    comment = session.get(TaskComment, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Комментарий не найден")

    comment.is_pinned = not comment.is_pinned
    session.add(comment)
    session.commit()
    return {"status": "success", "is_pinned": comment.is_pinned}


@task_router.delete("/tasks/{id_task}/assign/{user_login}", summary="Снять исполнителя с задачи")
def unassign_task_route(id_task: int, user_login: str, session: Session = Depends(get_session),
                        current_user: Users = Depends(manager_required)):
    """
    Эндпоинт для снятия конкретного пользователя с задачи.
    """
    from app.FastAPI.models import TaskAssignment
    assignment = session.exec(
        select(TaskAssignment).where(TaskAssignment.task_id == id_task, TaskAssignment.user_login == user_login)
    ).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Исполнитель не найден в этой задаче")
    session.delete(assignment)
    session.commit()
    return {"status": "success"}


@task_router.post("/tasks/{id_task}/files", summary="Загрузить файл в БД")
async def upload_file_route(id_task: int, file: UploadFile = File(...), session: Session = Depends(get_session),
                            current_user: Users = Depends(employee_required)):
    """
    Эндпоинт для прикрепления файла к задаче.
    Сохраняет файл целиком в базу данных в формате BLOB.
    """
    from app.FastAPI.models import TaskFile

    file_bytes = await file.read()  # Читаем файл целиком в оперативную память

    new_file = TaskFile(
        task_id=id_task,
        user_login=current_user.login,
        file_name=file.filename,
        file_data=file_bytes,
        file_type=file.content_type or "application/octet-stream"
    )
    session.add(new_file)
    session.commit()
    return {"status": "success", "file_name": file.filename}


@task_router.get("/files/{file_id}/download", summary="Скачать файл из БД")
def download_file_route(file_id: int, session: Session = Depends(get_session)):
    """
    Эндпоинт для скачивания ранее загруженного файла.
    
    Извлекает BLOB из базы данных и возвращает его в виде потока с правильными заголовками.
    """
    from app.FastAPI.models import TaskFile
    file_record = session.get(TaskFile, file_id)
    if not file_record:
        raise HTTPException(status_code=404, detail="Файл не найден")

    # Кодируем имя файла, чтобы русские буквы скачивались корректно
    encoded_name = urllib.parse.quote(file_record.file_name)

    # Возвращаем файл напрямую из базы данных
    return Response(
        content=file_record.file_data,
        media_type=file_record.file_type,
        headers={"Content-Disposition": f"attachment; filename*=utf-8''{encoded_name}"}
    )