from argon2 import PasswordHasher
from fastapi import HTTPException, status
from fastapi.params import Depends
from jose import jwt, JWTError
from sqlmodel import select, Session
from app.FastAPI.db.session import get_session
from app.FastAPI.models import Users
from app.FastAPI.core.security import create_access_token
from datetime import timedelta
from app.FastAPI.core.config import settings
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def password_hasher():
    """
    Возвращает экземпляр хэшера паролей Argon2.
    Используется для безопасного хеширования и проверки паролей пользователей.
    """
    ph = PasswordHasher()
    return ph

def login(username: str, password: str, session: Session=Depends(get_session)):
    """
    Аутентифицирует пользователя по логину и паролю.
    
    1. Ищет пользователя в базе данных по логину.
    2. Сверяет введенный пароль с хешем из базы данных с помощью Argon2.
    3. Генерирует и возвращает JWT access_token в случае успеха.
    """
    user = session.exec(select(Users).where(Users.login == username)).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверные учетные данные")
    try:
        if not user.password or not isinstance(user.password, str):
            logger.error(f"Пароль для пользователя '{username}' отсутствует или не является строкой.")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверные учетные данные")
        logger.debug(f"Проверяем введенный пароль '{password}' с хешем из базы данных.")
        password_hasher().verify(user.password, password)
        logger.info(f"Проверка пароля для пользователя '{username}' успешна.")
    except Exception as e:
        logger.error(f"Проверка пароля не удалась: {e}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверные учетные данные")

    if not settings.SECRET_KEY:
        logger.error("SECRET_KEY не установлен в настройках.")
        raise HTTPException(status_code=500, detail="SECRET_KEY не установлен")

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.login, "role": user.role}, expires_delta=access_token_expires
    )
    logger.info(f"Успешная аутентификация для пользователя '{username}'. Access-токен сгенерирован.")
    return {"access_token": access_token, "token_type": "bearer"}

def refresh_access_token(access_token: str, session: Session):
    """
    Обновляет JWT access-токен пользователя.
    
    Декодирует предоставленный токен для получения логина пользователя,
    проверяет его существование в БД и, в случае успеха, 
    генерирует новую пару токенов (access_token и refresh_token).
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(access_token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        user = session.exec(select(Users).where(Users.login == username)).first()
        if user is None:
            raise credentials_exception

        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        new_access_token = create_access_token(
            data={"sub": user.login, "role": user.role}, expires_delta=access_token_expires
        )
        new_refresh_token = create_access_token(
            data={"sub": user.login, "type": "refresh"}, expires_delta=timedelta(days=7)
        )
        logger.info(f"Access-токен обновлен для пользователя '{username}'.")
        return {
            "access_token": new_access_token,
            "token_type": "bearer",
            "refresh_token": new_refresh_token
        }
    except JWTError:
        raise credentials_exception
