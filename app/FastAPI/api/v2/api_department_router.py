from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from sqlmodel import Session
from app.FastAPI.controllers.department_controller import (
    get_departments, get_department_by_id, create_department, update_department, delete_department
)
from app.FastAPI.db.session import get_session
from app.FastAPI.models import Departments
from app.FastAPI.models import Users
from app.FastAPI.schemas.department_schema import DepartmentCreate, DepartmentUpdate
from app.FastAPI.core.security import employee_required, admin_required, manager_required

department_router = APIRouter(tags=["Отделы"])

@department_router.get("/departments", response_model=List[Departments], summary="Получить список всех отделов")
def get_departments_route(session: Session = Depends(get_session), current_user: Users = Depends(employee_required)):
    """
    Эндпоинт для получения списка всех подразделений (API v2).
    
    Доступен всем авторизованным сотрудникам.
    """
    return get_departments(session)

@department_router.get("/departments/{id_department}", response_model=Departments, summary="Получить информацию о конкретном отделе")
def get_department_by_id_route(id_department: int, session: Session = Depends(get_session), current_user: Users = Depends(employee_required)):
    """
    Эндпоинт для получения подробной информации об отделе по ID (API v2).
    """
    return get_department_by_id(id_department, session)

@department_router.post("/departments", response_model=Departments, status_code=status.HTTP_201_CREATED, summary="Создать новый отдел")
def create_department_route(department: DepartmentCreate, session: Session = Depends(get_session), current_user: Users = Depends(admin_required)):
    """
    Эндпоинт для создания нового отдела (API v2).
    
    Доступен исключительно администраторам.
    """
    return create_department(department, session)

@department_router.put("/departments/{id_department}", response_model=Departments, summary="Обновить информацию о отделе")
def update_department_route(id_department: int, department_update: DepartmentUpdate, session: Session = Depends(get_session), current_user: Users = Depends(admin_required)):
    """
    Эндпоинт для редактирования информации об отделе (API v2).
    
    Доступен исключительно администраторам.
    """
    return update_department(id_department, department_update, session)

@department_router.delete("/departments/{id_department}", status_code=status.HTTP_204_NO_CONTENT, summary="Удалить отдел")
def delete_department_route(id_department: int, session: Session = Depends(get_session), current_user: Users = Depends(admin_required)):
    """
    Эндпоинт для удаления отдела (API v2).
    
    Доступен исключительно администраторам. Возвращает пустой ответ 204.
    """
    delete_department(id_department, session)