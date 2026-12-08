import logging
import random
from datetime import date, timedelta
from fastapi import HTTPException, status
from sqlmodel import Session, select
from typing import List

from app.FastAPI.models import Users, Tasks, TaskAssignment, Departments

logger = logging.getLogger(__name__)


def _populate_user_tasks(user: Users, session: Session):
    """
    Связывает задачи с пользователем. Превращает объект БД в словарь для FastAPI.
    
    Подгружает краткую информацию обо всех задачах, назначенных на данного пользователя,
    и информацию о его подразделении.
    """
    task_ids = session.exec(
        select(TaskAssignment.task_id).where(TaskAssignment.user_login == user.login)
    ).all()
    tasks = []
    if task_ids:
        tasks_objs = session.exec(select(Tasks).where(Tasks.id_task.in_(task_ids))).all()
        tasks = [{"id_task": t.id_task, "title": t.title, "status": t.status} for t in tasks_objs]

    user_dict = user.model_dump()
    user_dict["assigned_tasks_list"] = tasks
    
    if user.department_id:
        dept = session.get(Departments, user.department_id)
        if dept:
            user_dict["department"] = dept.model_dump()
    else:
        user_dict["department"] = None

    return user_dict


def get_users(session: Session, current_user: Users = None):
    """
    Возвращает список пользователей системы в зависимости от роли запрашивающего.
    
    Администратор видит всех пользователей.
    Менеджер видит только сотрудников (employee) из своего отдела.
    """
    if current_user and current_user.role == "admin":
        users = session.exec(select(Users)).all()
    else:
        users = session.exec(
            select(Users).where(
                Users.department_id == current_user.department_id,
                Users.role == "employee"
            )
        ).all()

    return [_populate_user_tasks(u, session) for u in users]


def get_user_by_login(login: str, session: Session):
    """
    Извлекает подробную информацию о конкретном пользователе по его логину.
    
    Возвращает пользователя со списком его задач и отделом. Если не найден — HTTP 404.
    """
    user = session.get(Users, login)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return _populate_user_tasks(user, session)


def create_user(user_data, session: Session):
    """
    Регистрирует нового пользователя в системе.
    
    Хеширует пароль с помощью Argon2. Если при создании явно не указан отдел,
    выбирает его случайно. Если создается обычный сотрудник ('employee'),
    автоматически генерирует и назначает ему стартовый пакет задач для онбординга.
    """
    from app.FastAPI.controllers.auth_controller import password_hasher
    hashed_password = password_hasher().hash(user_data.password)

    # Автоматический выбор случайного отдела (1, 2 или 3), если он не указан явно
    dept_id = user_data.department_id
    if not dept_id:
        dept_id = random.choice([1, 2, 3])

    new_user = Users(
        login=user_data.login,
        password=hashed_password,
        role=user_data.role or "employee",
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        patronymic=user_data.patronymic or "",
        email=str(user_data.email),
        phone=user_data.phone or "",
        inn=user_data.inn or "",
        snils=user_data.snils or "",
        birth_date=user_data.birth_date,
        department_id=dept_id
    )
    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    # Если создан обычный сотрудник (employee), автоматически выдаем стартовый пакет базовых задач
    if new_user.role == "employee":
        starter_tasks = [
            {
                "title": "Изучить регламент и структуру компании",
                "description": "Прочитать базовые документы по процессам разработки и внутреннему взаимодействию подразделений.",
                "priority": "средняя",
                "status": "новая"
            },
            {
                "title": "Развернуть рабочее окружение проекта",
                "description": "Установить Docker, настроить базы данных, проверить подключение к API бэкенда.",
                "priority": "высокая",
                "status": "в процессе"
            },
            {
                "title": "Пройти инструктаж у руководителя отдела",
                "description": "Провести ознакомительную встречу с менеджером для утверждения индивидуального плана работы.",
                "priority": "низкая",
                "status": "новая"
            }
        ]

        for st in starter_tasks:
            # Создаем задачу, принадлежащую выбранному случайному отделу
            task_obj = Tasks(
                title=st["title"],
                description=st["description"],
                status=st["status"],
                priority=st["priority"],
                deadline=date.today() + timedelta(days=7),  # Срок выполнения — неделя
                department_id=dept_id
            )
            session.add(task_obj)
            session.commit()
            session.refresh(task_obj)

            # Назначаем нового сотрудника исполнителем этой задачи
            assignment = TaskAssignment(task_id=task_obj.id_task, user_login=new_user.login)
            session.add(assignment)
            session.commit()

    return _populate_user_tasks(new_user, session)


def update_user(login: str, user_update, session: Session):
    """
    Обновляет данные профиля пользователя.
    
    Принимает словарь обновляемых полей. Учитывает специфичную конвертацию
    поля email (в строку) из Pydantic объекта. Если пользователь не найден — HTTP 404.
    """
    user = session.get(Users, login)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    update_data = user_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if key == "email":
            setattr(user, key, str(value))
        else:
            setattr(user, key, value)

    session.add(user)
    session.commit()
    session.refresh(user)
    return _populate_user_tasks(user, session)


def delete_user(login: str, session: Session):
    """
    Удаляет пользователя из системы по его логину.
    """
    user = session.get(Users, login)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    # Вручную удаляем связанные записи (foreign keys), чтобы избежать ошибки 500
    from app.FastAPI.models import TaskAssignment, PinnedTask, TaskComment, TaskFile
    assignments = session.exec(select(TaskAssignment).where(TaskAssignment.user_login == login)).all()
    for a in assignments: session.delete(a)

    pins = session.exec(select(PinnedTask).where(PinnedTask.user_login == login)).all()
    for p in pins: session.delete(p)

    comments = session.exec(select(TaskComment).where(TaskComment.user_login == login)).all()
    for c in comments: session.delete(c)

    files = session.exec(select(TaskFile).where(TaskFile.user_login == login)).all()
    for f in files: session.delete(f)

    # Примечание: TaskHistory.changed_by - просто строка, FK нет, так что историю оставляем для аудита.

    session.delete(user)
    session.commit()