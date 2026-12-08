import logging
from fastapi import HTTPException, status
from sqlmodel import Session, select
from typing import List

from app.FastAPI.models import Departments

logger = logging.getLogger(__name__)


def get_departments(session: Session):
    """
    Возвращает список всех подразделений (отделов) из базы данных.
    """
    return session.exec(select(Departments).order_by(Departments.id_department)).all()


def get_department_by_id(id_department: int, session: Session):
    """
    Извлекает информацию о подразделении по его идентификатору.
    
    Если подразделение с указанным ID не найдено, выбрасывает HTTP 404.
    """
    dept = session.get(Departments, id_department)
    if not dept:
        raise HTTPException(status_code=404, detail=f"Подразделение с ID {id_department} не найдено")
    return dept


def create_department(department_data, session: Session):
    """
    Создает новое подразделение в базе данных.
    
    Принимает схему с данными (имя, описание), сохраняет запись
    в БД и возвращает созданный объект Departments.
    """
    new_dept = Departments(
        name=department_data.name,
        description=department_data.description
    )
    session.add(new_dept)
    session.commit()
    session.refresh(new_dept)
    return new_dept


def update_department(id_department: int, department_update, session: Session):
    """
    Обновляет данные существующего подразделения.
    
    Частично или полностью обновляет поля записи по ID.
    Если подразделение не найдено, выбрасывает HTTP 404.
    """
    dept = session.get(Departments, id_department)
    if not dept:
        raise HTTPException(status_code=404, detail="Отдел не найден")

    update_data = department_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(dept, key, value)

    session.add(dept)
    session.commit()
    session.refresh(dept)
    return dept


def delete_department(id_department: int, session: Session):
    """
    Удаляет подразделение из базы данных по его идентификатору.
    
    Если подразделение не найдено, выбрасывает HTTP 404.
    """
    dept = session.get(Departments, id_department)
    if not dept:
        raise HTTPException(status_code=404, detail="Отдел не найден")
    session.delete(dept)
    session.commit()