import os
import sys
from sqlalchemy import create_engine, text

# НАСИЛЬНО читаем .env в обход багов сторонних библиотек
env_path = os.path.join(os.getcwd(), ".env")
if os.path.exists(env_path):
    with open(env_path, "r", encoding="ascii", errors="ignore") as f:
        for line in f:
            if line.startswith("DATABASE_URL="):
                os.environ["DATABASE_URL"] = line.split("=", 1)[1].strip()

DATABASE_URL = os.environ.get("DATABASE_URL")
if not DATABASE_URL:
    print("Ошибка: DATABASE_URL не найден в файле .env")
    sys.exit(1)

try:
    base_url, db_name = DATABASE_URL.rsplit('/', 1)
    admin_url = f"{base_url}/postgres"
except ValueError:
    print("Ошибка: Неверный формат DATABASE_URL.")
    sys.exit(1)

engine = create_engine(admin_url, isolation_level="AUTOCOMMIT")

def drop_db():
    print(f"Подключение к серверу СУБД для удаления базы '{db_name}'...")
    try:
        with engine.connect() as conn:
            conn.execute(text(f"SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = '{db_name}' AND pid <> pg_backend_pid();"))
            conn.execute(text(f"DROP DATABASE IF EXISTS {db_name}"))
        print(f"УСПЕХ: База данных '{db_name}' полностью удалена!")
    except Exception as e: print(f"ОШИБКА при удалении: {e}")

def create_db():
    print(f"Проверка базы данных '{db_name}'...")
    try:
        with engine.connect() as conn:
            res = conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'")).fetchone()
            if not res:
                print(f"Создание новой пустой базы '{db_name}'...")
                conn.execute(text(f"CREATE DATABASE {db_name}"))
                print("УСПЕХ: База данных создана!")
            else: print("База данных уже существует.")
    except Exception as e: print(f"ОШИБКА при создании: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(1)
    if sys.argv[1] == "drop": drop_db()
    elif sys.argv[1] == "create": create_db()