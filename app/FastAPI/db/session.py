from contextlib import contextmanager
from sqlmodel import Session, create_engine
from app.FastAPI.db.database import engine

def get_session():
    """
    Генератор сессий для работы с базой данных через SQLModel.
    Используется в качестве зависимости (Depends) в FastAPI эндпоинтах.
    """
    with Session(engine) as session:
        yield session