from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from sqlmodel import Session

from app.FastAPI.controllers.users_controller import (
    get_users, get_user_by_login, create_user, update_user, delete_user
)
from app.FastAPI.db.session import get_session
from app.FastAPI.models import Users
from app.FastAPI.schemas.user_schema import UserCreate, UserRead, UserUpdate
from app.FastAPI.core.security import employee_required, manager_required, admin_required

users_router = APIRouter(tags=["Пользователи"])


@users_router.get("/users", response_model=List[UserRead], summary="Получить список всех пользователей")
def get_users_route(session: Session = Depends(get_session), current_user: Users = Depends(manager_required)):
    """
    Эндпоинт для получения списка всех пользователей системы (API v2).
    
    Доступен только администраторам и менеджерам. 
    Менеджеры видят только сотрудников своего отдела.
    """
    if current_user.role not in ["admin", "manager"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Доступ запрещен: требуется роль администратора или менеджера")
    return get_users(session, current_user)


@users_router.get("/users/{login}", response_model=UserRead, summary="Получить информацию о пользователе по логину")
def get_user_by_login_route(login: str, session: Session = Depends(get_session),
                            current_user: Users = Depends(employee_required)):
    """
    Эндпоинт для извлечения профиля конкретного пользователя (API v2).
    """
    return get_user_by_login(login, session)


@users_router.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED,
                   summary="Создать нового пользователя")
def create_user_route(user: UserCreate, session: Session = Depends(get_session),
                      current_user: Users = Depends(admin_required)):
    """
    Эндпоинт для регистрации нового пользователя в системе (API v2).
    
    Доступен исключительно администраторам.
    """
    return create_user(user, session)


@users_router.put("/users/{login}", response_model=UserRead, summary="Обновить информацию о пользователе")
def update_user_route(login: str, user_update: UserUpdate, session: Session = Depends(get_session),
                      current_user: Users = Depends(manager_required)):
    """
    Эндпоинт для обновления данных профиля пользователя (API v2).
    
    Администратор может редактировать любого пользователя.
    Менеджер может редактировать только сотрудников своего подразделения.
    """
    target_user = session.get(Users, login)
    if not target_user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    if current_user.role == "manager":
        if target_user.department_id != current_user.department_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Вы не можете управлять сотрудниками чужого отдела"
            )
    elif current_user.role != "admin" and current_user.login != login:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Недостаточно прав")

    return update_user(login, user_update, session)


@users_router.delete("/users/{login}", status_code=status.HTTP_204_NO_CONTENT, summary="Удалить пользователя")
def delete_user_route(login: str, session: Session = Depends(get_session),
                      current_user: Users = Depends(admin_required)):
    """
    Эндпоинт для полного удаления пользователя из базы данных (API v2).
    
    Доступен исключительно администраторам.
    """
    delete_user(login, session)