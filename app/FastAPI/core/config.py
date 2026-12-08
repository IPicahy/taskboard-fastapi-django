import os
from pathlib import Path
from dotenv import load_dotenv

# Находим корневую директорию проекта (app/FastAPI/core/ -> app/FastAPI/ -> app/ -> TaskBoard/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
env_file = PROJECT_ROOT / '.env'

if env_file.exists():
    load_dotenv(dotenv_path=env_file)
else:
    load_dotenv()

class Settings:
    """Класс для хранения настроек приложения."""
    DATABASE_URL: str = os.getenv("DATABASE_URL")
    SECRET_KEY: str = os.getenv("SECRET_KEY")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))

settings = Settings()