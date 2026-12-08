from fastapi import APIRouter, Depends, HTTPException, status, Form
from sqlmodel import Session
from app.FastAPI.controllers.auth_controller import login as auth_login, refresh_access_token as auth_refresh
from app.FastAPI.db.session import get_session
from app.FastAPI.models import Users

auth_router = APIRouter(prefix="/auth", tags=["Аутентификация"])

@auth_router.post("/login", response_model=dict, summary="Вход в систему")
def login_route(
    username: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_session)
):
    """
    Эндпоинт аутентификации пользователя по логину и паролю.
    
    Принимает данные формы (Form-data). В случае успеха возвращает JWT access_token.
    """
    return auth_login(username, password, session)

@auth_router.post("/refresh", response_model=dict, summary="Обновление токена доступа")
def refresh_token_route(refresh_token: str = Form(...), session: Session = Depends(get_session)):
    """
    Эндпоинт обновления JWT-токена.
    
    Принимает действующий refresh_token и возвращает новую пару 
    access_token и refresh_token для продления сессии пользователя.
    """
    return auth_refresh(refresh_token, session)
