from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from sqlmodel import Session
from app.FastAPI.controllers.category_controller import (
    get_categories, get_category_by_id, create_category, update_category, del_category
)
from app.FastAPI.db.session import get_session
from app.FastAPI.models import Category
from app.FastAPI.schemas.category_schema import CategoryCreated
from app.FastAPI.models import Users
from app.FastAPI.core.security import employee_required, admin_required

category_router = APIRouter(tags=["Категории"])

@category_router.get("/categories", response_model=List[Category], summary="Получить список всех категорий")
def get_categories_route(session: Session = Depends(get_session), current_user: Users = Depends(employee_required)):
    """
    Эндпоинт для получения списка всех доступных категорий (API v2).
    
    Доступен всем авторизованным пользователям (сотрудникам, менеджерам, админам).
    Возвращает массив объектов Category.
    """
    return get_categories(session)

@category_router.get("/categories/{id_category}", response_model=Category, summary="Получить информацию о категории")
def get_category_by_id_route(id_category: int, session: Session = Depends(get_session), current_user: Users = Depends(employee_required)):
    """
    Эндпоинт для извлечения информации о конкретной категории по её ID (API v2).
    
    Доступен всем авторизованным пользователям.
    """
    return get_category_by_id(id_category, session)

@category_router.post("/categories", response_model=Category, status_code=status.HTTP_201_CREATED, summary="Создать новую категорию")
def create_category_route(category: CategoryCreated, session: Session = Depends(get_session), current_user: Users = Depends(admin_required)):
    """
    Эндпоинт для создания новой категории (API v2).
    
    Доступен исключительно пользователям с ролью 'admin'. 
    Возвращает созданный объект категории.
    """
    return create_category(category, session)

@category_router.put("/categories/{id_category}", response_model=Category, summary="Обновить информацию о категории")
def update_category_route(id_category: int, category_update: CategoryCreated, session: Session = Depends(get_session), current_user: Users = Depends(admin_required)):
    """
    Эндпоинт для обновления данных существующей категории (API v2).
    
    Доступен исключительно администраторам.
    """
    return update_category(id_category, category_update, session)

@category_router.delete("/categories/{id_category}", status_code=status.HTTP_204_NO_CONTENT, summary="Удалить категорию")
def delete_category_route(id_category: int, session: Session = Depends(get_session), current_user: Users = Depends(admin_required)):
    """
    Эндпоинт для полного удаления категории из системы (API v2).
    
    Доступен исключительно администраторам. Возвращает статус 204 No Content.
    """
    del_category(id_category, session)