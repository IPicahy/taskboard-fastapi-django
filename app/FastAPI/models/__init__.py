from typing import Optional
from datetime import date, datetime
from sqlmodel import SQLModel, Field
from sqlalchemy import Column, LargeBinary

class Departments(SQLModel, table=True):
    __tablename__ = "departments"
    id_department: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: Optional[str] = None

class Users(SQLModel, table=True):
    __tablename__ = "users"
    login: str = Field(primary_key=True)
    password: str
    role: str = Field(default="employee")
    first_name: str
    last_name: str
    patronymic: str
    email: str
    phone: str
    passport: Optional[str] = None
    inn: str
    snils: str
    birth_date: date
    department_id: Optional[int] = Field(default=None, foreign_key="departments.id_department")

class Category(SQLModel, table=True):
    __tablename__ = "categories"
    id_category: Optional[int] = Field(default=None, primary_key=True)
    title_category: str

class Tasks(SQLModel, table=True):
    __tablename__ = "tasks"
    id_task: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: Optional[str] = None
    status: str = Field(default="новая")
    priority: str = Field(default="средний")
    deadline: date
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    department_id: int = Field(foreign_key="departments.id_department")

class TaskAssignment(SQLModel, table=True):
    __tablename__ = "task_assignments"
    id: Optional[int] = Field(default=None, primary_key=True)
    task_id: int = Field(foreign_key="tasks.id_task")
    user_login: str = Field(foreign_key="users.login")

class TaskHistory(SQLModel, table=True):
    __tablename__ = "task_history"
    id_history: Optional[int] = Field(default=None, primary_key=True)
    task_id: int = Field(foreign_key="tasks.id_task", ondelete="CASCADE")
    changed_by: str
    changed_at: datetime = Field(default_factory=datetime.utcnow)
    change_summary: str
    old_description: Optional[str] = None
    new_description: Optional[str] = None

# Добавьте в конец файла app/FastAPI/models/__init__.py

class TaskComment(SQLModel, table=True):
    __tablename__ = "task_comments"
    id: Optional[int] = Field(default=None, primary_key=True)
    task_id: int = Field(foreign_key="tasks.id_task", ondelete="CASCADE")
    user_login: str = Field(foreign_key="users.login", ondelete="CASCADE")
    content: str
    is_pinned: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class TaskFile(SQLModel, table=True):
    __tablename__ = "task_files"
    id: Optional[int] = Field(default=None, primary_key=True)
    task_id: int = Field(foreign_key="tasks.id_task", ondelete="CASCADE")
    user_login: str = Field(foreign_key="users.login", ondelete="CASCADE")
    file_name: str
    file_data: bytes = Field(sa_column=Column(LargeBinary)) # Хранилище байтов
    file_type: str = Field(default="application/octet-stream")
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)

class PinnedTask(SQLModel, table=True):
    __tablename__ = "pinned_tasks"
    id_pin: Optional[int] = Field(default=None, primary_key=True)
    task_id: int = Field(foreign_key="tasks.id_task", ondelete="CASCADE")
    user_login: str = Field(foreign_key="users.login", ondelete="CASCADE")
    pinned_at: datetime = Field(default_factory=datetime.utcnow)