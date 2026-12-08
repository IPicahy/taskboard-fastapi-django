from django.apps import AppConfig

class WebFrontendConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'web_frontend_django'  # <-- Исправлено
    verbose_name = 'Веб-интерфейс'