import os
import sys
from datetime import date, datetime, timedelta
from sqlalchemy import text
from sqlmodel import SQLModel, create_engine, Session, select, delete
from argon2 import PasswordHasher

# ЖЕЛЕЗОБЕТОННОЕ ИСПРАВЛЕНИЕ ПУТЕЙ (Чтобы Python видел папку 'app')
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.FastAPI.models import Users, Departments, Tasks, TaskAssignment, TaskHistory, TaskComment, TaskFile, PinnedTask

# Чтение .env
env_path = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(env_path):
    with open(env_path, "r", encoding="ascii", errors="ignore") as f:
        for line in f:
            if line.startswith("DATABASE_URL="):
                os.environ["DATABASE_URL"] = line.split("=", 1)[1].strip() if "=" in line else line.split("=")[
                    1].strip()

DATABASE_URL = os.environ.get("DATABASE_URL")
if not DATABASE_URL:
    print("Ошибка: Переменная DATABASE_URL не установлена в .env")
    sys.exit(1)

engine = create_engine(DATABASE_URL)
ph = PasswordHasher()


def clear_db(session: Session):
    print("Очистка старых данных...")
    session.exec(delete(PinnedTask))
    session.exec(delete(TaskFile))
    session.exec(delete(TaskComment))
    session.exec(delete(TaskHistory))
    session.exec(delete(TaskAssignment))
    session.exec(delete(Tasks))
    session.exec(delete(Users))
    session.exec(delete(Departments))
    session.commit()


def main():
    print("=============================================================")
    print("ИНИЦИАЛИЗАЦИЯ БАЗЫ ДАННЫХ (БАЗОВАЯ СБОРКА)")
    print("=============================================================")
    SQLModel.metadata.create_all(engine)

    with Session(engine) as session:
        clear_db(session)

        print("Создание отделов...")
        dept1 = Departments(name="Отдел разработки", description="IT подразделение")
        session.add(dept1)
        session.commit()
        session.refresh(dept1)

        print("Создание системных профилей (admin, manager, user)...")
        admin = Users(
            login="admin", password=ph.hash("admin"), role="admin",
            first_name="Алексей", last_name="Админов", patronymic="",
            email="admin@taskflow.ru", phone="", inn="", snils="",
            department_id=None, birth_date=date(1990, 1, 1)
        )
        manager = Users(
            login="manager", password=ph.hash("manager"), role="manager",
            first_name="Михаил", last_name="Менеджеров", patronymic="",
            email="manager@taskflow.ru", phone="", inn="", snils="",
            department_id=dept1.id_department, birth_date=date(1988, 5, 12)
        )
        user = Users(
            login="user", password=ph.hash("user"), role="employee",
            first_name="Иван", last_name="Пользователев", patronymic="",
            email="user@taskflow.ru", phone="", inn="", snils="",
            department_id=dept1.id_department, birth_date=date(1995, 8, 24)
        )

        session.add(admin)
        session.add(manager)
        session.add(user)
        session.commit()

        print("Создание демонстрационных задач...")
        task1 = Tasks(
            title="Настроить сервер",
            description="Подготовить окружение для продакшена.",
            status="новая", priority="высокая",
            deadline=date.today() + timedelta(days=5),
            department_id=dept1.id_department
        )
        session.add(task1)
        session.commit()
        session.refresh(task1)

        session.add(TaskAssignment(task_id=task1.id_task, user_login="manager"))
        session.add(TaskAssignment(task_id=task1.id_task, user_login="user"))
        session.commit()

        print("\n=============================================================")
        print("СБОРКА ПРОЕКТА УСПЕШНО ЗАВЕРШЕНА!")
        print("Доступные роли для входа:")
        print("1. Логин: admin   | Пароль: admin")
        print("2. Логин: manager | Пароль: manager")
        print("3. Логин: user    | Пароль: user")
        print("=============================================================")


if __name__ == "__main__":
    main()