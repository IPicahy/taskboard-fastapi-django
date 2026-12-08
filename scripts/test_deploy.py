"""Базовый тест развёртывания: проверяет все критические точки проекта."""
import sys
import os

# Фиксируем путь к корню проекта
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

errors = []
passed = []

# ========================================
# 1. Импорт всех моделей
# ========================================
try:
    from app.FastAPI.models import (
        Users, Departments, Tasks, TaskAssignment,
        TaskHistory, TaskComment, TaskFile, PinnedTask, Category
    )
    passed.append("Импорт моделей (9 таблиц)")
except Exception as e:
    errors.append(f"Импорт моделей: {e}")

# ========================================
# 2. Импорт конфигурации и проверка .env
# ========================================
try:
    from app.FastAPI.core.config import settings
    assert settings.DATABASE_URL, "DATABASE_URL пуст!"
    assert settings.SECRET_KEY, "SECRET_KEY пуст!"
    assert settings.ALGORITHM, "ALGORITHM пуст!"
    passed.append(f"Конфиг (.env): DATABASE_URL загружен")
except Exception as e:
    errors.append(f"Конфиг (.env): {e}")

# ========================================
# 3. Импорт FastAPI приложения
# ========================================
try:
    from app.FastAPI.main import app
    assert app.title, "FastAPI app не имеет title"
    passed.append(f"FastAPI app: '{app.title}'")
except Exception as e:
    errors.append(f"FastAPI app: {e}")

# ========================================
# 4. Импорт Django settings
# ========================================
try:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
    sys.path.insert(0, os.path.join(PROJECT_ROOT, 'app'))
    sys.path.insert(0, os.path.join(PROJECT_ROOT, 'app', 'FastAPI'))
    import django
    django.setup()
    from django.conf import settings as dj_settings
    assert dj_settings.ROOT_URLCONF == 'core.urls'
    passed.append("Django settings: OK")
except Exception as e:
    errors.append(f"Django settings: {e}")

# ========================================
# 5. Проверка подключения к PostgreSQL
# ========================================
try:
    from sqlalchemy import create_engine, text
    from app.FastAPI.core.config import settings as cfg
    engine = create_engine(cfg.DATABASE_URL)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1")).fetchone()
        assert result[0] == 1
    passed.append("PostgreSQL подключение: OK")
except Exception as e:
    errors.append(f"PostgreSQL подключение: {e}")

# ========================================
# 6. Проверка наличия таблиц
# ========================================
try:
    from sqlalchemy import inspect
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    expected = ['departments', 'users', 'tasks', 'task_assignments', 
                'task_history', 'task_comments', 'task_files', 'pinned_tasks', 'categories']
    missing = [t for t in expected if t not in tables]
    if missing:
        errors.append(f"Таблицы в БД: отсутствуют {missing}")
    else:
        passed.append(f"Таблицы в БД: все {len(expected)} на месте")
except Exception as e:
    errors.append(f"Таблицы в БД: {e}")

# ========================================
# 7. Проверка наличия демо-данных
# ========================================
try:
    from sqlmodel import Session, select
    with Session(engine) as session:
        users = session.exec(select(Users)).all()
        tasks = session.exec(select(Tasks)).all()
        depts = session.exec(select(Departments)).all()
        passed.append(f"Данные в БД: {len(users)} пользователей, {len(tasks)} задач, {len(depts)} отделов")
except Exception as e:
    errors.append(f"Данные в БД: {e}")

# ========================================
# 8. Проверка requirements.txt
# ========================================
try:
    from importlib.metadata import distribution, PackageNotFoundError
    with open(os.path.join(PROJECT_ROOT, 'requirements.txt'), 'r', encoding='utf-8') as f:
        reqs = [line.strip().split('==')[0].split('>=')[0].split('[')[0] 
                for line in f if line.strip() and not line.startswith('#')]
    missing_pkgs = []
    for req in reqs:
        try:
            distribution(req)
        except PackageNotFoundError:
            missing_pkgs.append(req)
    if missing_pkgs:
        errors.append(f"requirements.txt: НЕ УСТАНОВЛЕНЫ: {missing_pkgs}")
    else:
        passed.append(f"requirements.txt: все {len(reqs)} пакетов установлены")
except Exception as e:
    errors.append(f"requirements.txt: {e}")

# ========================================
# 9. Проверка утилит (db_manager, initialize_db, populate_db_faker)
# ========================================
try:
    from utils.db_manager import create_db, drop_db
    passed.append("utils.db_manager: импортируется")
except Exception as e:
    errors.append(f"utils.db_manager: {e}")

try:
    from utils.initialize_db import main as init_main
    passed.append("utils.initialize_db: импортируется")
except Exception as e:
    errors.append(f"utils.initialize_db: {e}")

try:
    from utils.populate_db_faker import main as faker_main
    passed.append("utils.populate_db_faker: импортируется")
except Exception as e:
    errors.append(f"utils.populate_db_faker: {e}")

# ========================================
# ИТОГИ
# ========================================
print()
print("=" * 60)
print("  РЕЗУЛЬТАТЫ БАЗОВОГО ТЕСТА РАЗВЁРТЫВАНИЯ")
print("=" * 60)

for p in passed:
    print(f"  [OK] {p}")

if errors:
    print()
    for e in errors:
        print(f"  [!!] {e}")
    print()
    print(f"ИТОГ: {len(passed)} ПРОЙДЕНО / {len(errors)} ОШИБОК")
    sys.exit(1)
else:
    print()
    print(f"ИТОГ: ВСЕ {len(passed)} ПРОВЕРОК ПРОЙДЕНЫ УСПЕШНО!")
    sys.exit(0)
