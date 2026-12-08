import sys
from os.path import abspath, dirname

sys.path.insert(0, dirname(dirname(abspath(__file__))))

from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context
from app.FastAPI.models import SQLModel  # Импортируем вашу базу моделей
from app.FastAPI.core.config import settings  # Предполагаем наличие конфига с URL БД

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Указываем метаданные SQLModel для автогенерации
target_metadata = SQLModel.metadata


def run_migrations_online() -> None:
    # Динамическая замена URL из настроек приложения (лучшая практика)
    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = settings.DATABASE_URL

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            render_as_batch=True  # Полезно для SQLite/Postgres изменений
        )

        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()