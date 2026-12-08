import os
import sys
from pathlib import Path

def main():
    # Добавляем родительскую папку 'app' в пути поиска Python, 
    # чтобы Django увидел приложение 'web_frontend_django'
    app_dir = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(app_dir))
    
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed?"
        ) from exc
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    main()