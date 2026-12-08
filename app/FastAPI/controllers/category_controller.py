from fastapi import HTTPException, status
from typing import List
from sqlmodel import select, Session
from app.FastAPI.models import Category
from app.FastAPI.schemas.category_schema import CategoryCreated
from sqlalchemy.exc import IntegrityError


def get_categories(session: Session) -> List[Category]:
    """
    Извлекает список всех категорий из базы данных.
    
    Возвращает полный список объектов Category. В случае ошибки при чтении
    выполняет откат транзакции (rollback) и пробрасывает HTTP 500.
    """
    try:
        sql = select(Category)
        return session.exec(sql).all()
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Внутренняя ошибка сервера: {str(e)}")

def get_category_by_id(id_category: int, session: Session) -> Category:
    """
    Извлекает информацию о конкретной категории по её ID.
    
    Если категория не найдена, выбрасывает исключение HTTP 404.
    """
    try:
        category = session.get(Category, id_category)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail=f"Категория с ID {id_category} не найдена")
        return category
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Внутренняя ошибка сервера: {str(e)}")

def create_category(category_data: CategoryCreated, session: Session) -> Category:
    """
    Создает новую категорию в базе данных.
    
    Принимает данные категории, сохраняет их и возвращает созданный объект.
    При нарушении уникальности или ограничений БД пробрасывает HTTP 400.
    """
    try:
        category = Category(
            title_category=category_data.title_category
        )
        session.add(category)
        session.commit()
        session.refresh(category)
        return category
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Ошибка: дубликат или нарушение целостности данных")
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Внутренняя ошибка сервера: {str(e)}")

def update_category(id_category: int, category_update: CategoryCreated, session: Session) -> Category:
    """
    Обновляет данные существующей категории по её ID.
    
    Если категория не найдена, пробрасывает HTTP 404.
    """
    try:
        category = session.get(Category, id_category)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail=f"Категория с ID {id_category} не найдена")
        category.title_category = category_update.title_category
        session.add(category)
        session.commit()
        session.refresh(category)
        return category
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Внутренняя ошибка сервера: {str(e)}")

def del_category(id_category: int, session: Session) -> str:
    """
    Удаляет категорию из базы данных по её ID.
    
    Если категория не найдена, пробрасывает HTTP 404. Возвращает строковое
    сообщение об успешном удалении.
    """
    try:
        result = session.get(Category, id_category)
        if not result:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена")
        session.delete(result)
        session.commit()
        return f"Категория с ID {id_category} удалена"
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Внутренняя ошибка сервера: {str(e)}")