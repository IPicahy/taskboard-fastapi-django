import os
import sys
import random
from datetime import date, timedelta, datetime
from faker import Faker
from sqlalchemy import text
from sqlmodel import Session, select, delete, SQLModel, create_engine
from argon2 import PasswordHasher

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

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
fake = Faker('ru_RU')
ph = PasswordHasher()

from app.FastAPI.models import Users, Departments, Tasks, TaskAssignment, TaskHistory, TaskComment, TaskFile, PinnedTask


def clear_tables(session: Session):
    print("Очистка таблиц перед стресс-тестом...")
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
    print("Запуск массивного стресс-теста базы данных...")
    SQLModel.metadata.create_all(engine)

    with Session(engine) as session:
        clear_tables(session)

        print("Создание инфраструктуры отделов...")
        dept_names = ["Отдел 1", "Отдел 2"]
        departments = []
        for name in dept_names:
            d = Departments(name=name, description=f"Служебный {name} компании")
            session.add(d)
            session.commit()
            session.refresh(d)
            departments.append(d)

        print("Создание системных профилей (admin, manager, user)...")
        base_admin = Users(
            login="admin", password=ph.hash("admin"), role="admin",
            first_name="Алексей", last_name="Админов", patronymic="",
            email="admin@taskflow.ru", phone=fake.phone_number()[:15], inn="", snils="",
            department_id=None, birth_date=date(1990, 1, 1)
        )
        base_manager = Users(
            login="manager", password=ph.hash("manager"), role="manager",
            first_name="Михаил", last_name="Менеджеров", patronymic="",
            email="manager@taskflow.ru", phone=fake.phone_number()[:15], inn="", snils="",
            department_id=departments[0].id_department, birth_date=date(1988, 5, 12)
        )
        base_user = Users(
            login="user", password=ph.hash("user"), role="employee",
            first_name="Иван", last_name="Пользователев", patronymic="",
            email="user@taskflow.ru", phone=fake.phone_number()[:15], inn="", snils="",
            department_id=departments[0].id_department, birth_date=date(1995, 8, 24)
        )
        session.add_all([base_admin, base_manager, base_user])
        session.commit()

        print("Генерация 100 фейковых сотрудников...")
        roles_pool = ["employee", "employee", "employee", "manager"]
        for i in range(100):
            chosen_dept = random.choice(departments)
            fake_user = Users(
                login=f"worker_{i}", password=ph.hash("password123"),
                role=random.choice(roles_pool), first_name=fake.first_name(),
                last_name=fake.last_name(), patronymic=fake.middle_name(),
                email=fake.email(), phone=fake.phone_number()[:15], inn="", snils="",
                department_id=chosen_dept.id_department,
                birth_date=fake.date_of_birth(minimum_age=20, maximum_age=50)
            )
            session.add(fake_user)
        session.commit()

        db_users = session.exec(select(Users)).all()
        dept_users_map = {d.id_department: [] for d in departments}
        for u in db_users:
            if u.department_id:
                dept_users_map[u.department_id].append(u.login)

        print("Генерация 1000 задач со связями участников...")
        task_titles = ["Оптимизация базы", "Настройка серверов", "Патч безопасности", "Аудит системы"]
        for i in range(1000):
            chosen_dept = random.choice(departments)
            task = Tasks(
                title=f"{random.choice(task_titles)} #{i + 1}",
                description=fake.text(max_nb_chars=100),
                status=random.choice(["новая", "в процессе", "завершена"]),
                priority=random.choice(["низкий", "средний", "высокий"]),
                created_at=datetime.utcnow() - timedelta(days=random.randint(1, 30)),
                deadline=date.today() + timedelta(days=random.randint(1, 15)),
                department_id=chosen_dept.id_department
            )
            session.add(task)
            session.commit()
            session.refresh(task)

            available_logins = dept_users_map[chosen_dept.id_department]
            assigned_logins = []
            if available_logins:
                assigned_logins = random.sample(available_logins, random.randint(1, min(3, len(available_logins))))
                for login in assigned_logins:
                    session.add(TaskAssignment(task_id=task.id_task, user_login=login))
            
            # Генерация комментариев к задаче (с вероятностью 50%)
            if random.random() > 0.5:
                num_comments = random.randint(1, 3)
                commenters = assigned_logins if assigned_logins else [base_user.login]
                for _ in range(num_comments):
                    commenter = random.choice(commenters)
                    session.add(TaskComment(
                        task_id=task.id_task,
                        user_login=commenter,
                        content=fake.text(max_nb_chars=150),
                        is_pinned=random.random() > 0.8,
                        created_at=task.created_at + timedelta(hours=random.randint(1, 48))
                    ))
            
            # Генерация закрепов задачи для пользователей (вероятность 10%)
            if random.random() > 0.9 and assigned_logins:
                pinner = random.choice(assigned_logins)
                session.add(PinnedTask(
                    task_id=task.id_task,
                    user_login=pinner,
                    pinned_at=task.created_at + timedelta(hours=random.randint(1, 24))
                ))

        session.commit()
        print("\n=============================================================")
        print("СТРЕСС-ТЕСТ УСПЕШНО СГЕНЕРИРОВАН (И БАЗА ГОТОВА К РАБОТЕ)!")
        print("=============================================================")


if __name__ == "__main__":
    main()