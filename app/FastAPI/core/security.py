from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt, JWTError
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session, select
from app.FastAPI.core.config import settings
from app.FastAPI.db.session import get_session
from app.FastAPI.models import Users
from unittest.mock import MagicMock
import logging

logger = logging.getLogger(__name__)
security = HTTPBearer()


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Создание JWT-токена."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_token(token: str):
    """Декодирование JWT-токена."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        return {"username": username}
    except JWTError:
        raise credentials_exception


def get_current_user(
        credentials: HTTPAuthorizationCredentials = Depends(security),
        session: Session = Depends(get_session)
):
    """Получение текущего пользователя по токену."""
    token = credentials.credentials
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role")
        if username is None or role is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    # Получаем пользователя из БД
    user = session.exec(select(Users).where(Users.login == username)).first()

    if user is None:
        logger.warning(f"Пользователь {username} не найден в БД при проверке токена")
        raise credentials_exception

    # === 🔧 БЕЗОПАСНОЕ СРАВНЕНИЕ РОЛЕЙ (исправляет проблему с MagicMock) ===
    user_role_attr = getattr(user, 'role', None)

    # Если это MagicMock — возвращаем пустую строку
    if isinstance(user_role_attr, MagicMock):
        user_role = ""
    elif user_role_attr is not None:
        user_role = str(user_role_attr)
    else:
        user_role = ""

    token_role = str(payload.get("role", ""))

    if user_role != token_role:
        logger.warning(
            f"Роль в токене ({token_role}) не совпадает с ролью в БД ({user_role}) "
            f"для пользователя {username}"
        )
        raise credentials_exception
    # ===

    return user


def admin_required(current_user: Users = Depends(get_current_user)):
    """Зависимость: только для администраторов."""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Доступ запрещен: требуется роль администратора"
        )
    return current_user


def manager_required(current_user: Users = Depends(get_current_user)):
    """Зависимость: для руководителей и администраторов."""
    if current_user.role not in ["admin", "ceo", "manager"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Доступ запрещен: требуется роль администратора, CEO или менеджера"
        )
    return current_user


def employee_required(current_user: Users = Depends(get_current_user)):
    """Зависимость: для всех авторизованных пользователей."""
    if current_user.role not in ["admin", "ceo", "manager", "employee"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Доступ запрещен: недостаточно прав"
        )
    return current_user