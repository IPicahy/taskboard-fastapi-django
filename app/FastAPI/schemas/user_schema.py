# app/schemas/user_schema.py
from pydantic import BaseModel, EmailStr, field_validator, ConfigDict, Field # <-- Импортирован Field
from typing import Optional, List # <-- Добавлен импорт Optional и List
from datetime import date
import re

class UserCreate(BaseModel):
    login: str = Field(..., description="Уникальный логин пользователя. Пример: 'ivanov'")
    password: str = Field(..., description="Пароль пользователя. Должен содержать латинские буквы, цифры и спецсимволы, длина не менее 8 символов.")
    first_name: str = Field(..., description="Имя пользователя. Пример: 'Иван'")
    last_name: str = Field(..., description="Фамилия пользователя. Пример: 'Иванов'")
    patronymic: Optional[str] = Field(None, description="Отчество пользователя. Можно оставить пустым. Пример: 'Иванович'")
    email: EmailStr = Field(..., description="Электронная почта пользователя. Пример: 'ivanov@example.com'")
    phone: Optional[str] = Field(None, description="Номер телефона пользователя. Пример: '+79123456789'")
    passport: Optional[str] = Field(None, description="Паспортные данные пользователя. Пример: '1234 567890'")
    inn: Optional[str] = Field(None, description="ИНН пользователя (12 цифр). Пример: '123456789012'")
    snils: Optional[str] = Field(None, description="СНИЛС пользователя (14 цифр). Пример: '123-456-789 12'")
    birth_date: Optional[date] = Field(None, description="Дата рождения пользователя. Пример: '1990-01-01'")
    role: str = Field(
        default="employee",
        description="Роль пользователя. Допустимые значения: 'admin', 'ceo', 'manager', 'employee'"
    )
    department_id: Optional[int] = Field(
        default=None,
        description="ID отдела, к которому принадлежит пользователь. Допустимые значения: 1 (Отдел разработки), 2 (Отдел тестирования), 3 (Отдел маркетинга)"
    )
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "login": "ivanov",
                "password": "P@ssw0rd123!",
                "first_name": "Иван",
                "last_name": "Иванов",
                "patronymic": "Иванович",
                "email": "ivanov@example.com",
                "phone": "+79123456789",
                "inn": "123456789012",
                "snils": "123-456-789 12",
                "birth_date": "1990-01-01",
                "role": "employee",
                "department_id": 1
            }
        }
    )
    @field_validator('password')
    def password_complexity(cls, v):
        pattern = r'^(?=.*[A-Za-z])(?=.*\d)(?=.*[!@#$%^&*()_+\-=\[\]{};:"\\|,.<>\/?]).{8,}$'
        if not re.match(pattern, v):
            raise ValueError('Пароль должен содержать латинские буквы, цифры и спецсимволы, длина не менее 8 символов')
        return v

class UserRead(UserCreate):
    login: str
    # --- ДОБАВЛЕНО: список назначенных задач ---
    assigned_tasks_list: Optional[List[dict]] = Field(default=[], description="Список назначенных задач (упрощённое представление).")
    department: Optional[dict] = None
    # ---

class UserUpdate(BaseModel):
    first_name: Optional[str] = Field(None, description="Новое имя пользователя. Пример: 'Петр'")
    last_name: Optional[str] = Field(None, description="Новая фамилия пользователя. Пример: 'Петров'")
    patronymic: Optional[str] = Field(None, description="Новое отчество пользователя. Пример: 'Петрович'")
    email: Optional[EmailStr] = Field(None, description="Новый адрес электронной почты. Пример: 'petrov@example.com'")
    phone: Optional[str] = Field(None, description="Новый номер телефона. Пример: '+79123456788'")
    passport: Optional[str] = Field(None, description="Новые паспортные данные. Пример: '1234 567890'")
    inn: Optional[str] = Field(None, description="Новый ИНН. Пример: '234567890123'")
    snils: Optional[str] = Field(None, description="Новый СНИЛС. Пример: '234-567-890 12'")
    birth_date: Optional[date] = Field(None, description="Новая дата рождения. Пример: '1985-05-05'")
    role: Optional[str] = Field(
        None,
        description="Новая роль пользователя. Допустимые значения: 'admin', 'ceo', 'manager', 'employee'"
    )
    department_id: Optional[int] = Field(
        None,
        description="Новый ID отдела. Допустимые значения: 1 (Отдел разработки), 2 (Отдел тестирования), 3 (Отдел маркетинга)"
    )
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "first_name": "Петр",
                "last_name": "Петров",
                "email": "petrov@example.com",
                "role": "manager",
                "department_id": 2
            }
        }
    )
