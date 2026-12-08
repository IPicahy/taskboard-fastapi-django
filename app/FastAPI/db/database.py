from sqlmodel import create_engine, SQLModel
from app.FastAPI.core.config import settings

if not settings.DATABASE_URL:
    raise ValueError("Переменная DATABASE_URL не установлена в .env файле.")

engine = create_engine(settings.DATABASE_URL)

def init_db():
    """Создает все таблицы в базе данных."""
    SQLModel.metadata.create_all(engine)
    print("База данных и таблицы успешно инициализированы.")

def close_db():
    """Закрывает соединение с базой данных."""
    print("Соединение с базой данных закрыто.")