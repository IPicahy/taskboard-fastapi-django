import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session
from app.FastAPI.main import app
from app.FastAPI.db.session import get_session
from app.FastAPI.core.security import create_access_token
from app.FastAPI.db.database import engine

@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Тесты используют существующую БД PostgreSQL, ничего не пересоздаем."""
    pass

@pytest.fixture(name="db_session")
def session_fixture():
    """Открывает сессию с использованием транзакции (SAVEPOINT) для изоляции тестов."""
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()



@pytest.fixture(name="client")
def client_fixture(db_session: Session):
    """Возвращает TestClient, переопределяя зависимость get_session."""
    def get_session_override():
        return db_session
        
    app.dependency_overrides[get_session] = get_session_override
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()

@pytest.fixture
def admin_token():
    """Генерирует токен для администратора."""
    return create_access_token(data={"sub": "admin", "role": "admin"})

@pytest.fixture
def manager_token():
    """Генерирует токен для менеджера."""
    return create_access_token(data={"sub": "manager", "role": "manager"})

@pytest.fixture
def user_token():
    """Генерирует токен для обычного пользователя."""
    return create_access_token(data={"sub": "user", "role": "employee"})

@pytest.fixture
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}

@pytest.fixture
def manager_headers(manager_token):
    return {"Authorization": f"Bearer {manager_token}"}

@pytest.fixture
def user_headers(user_token):
    return {"Authorization": f"Bearer {user_token}"}
