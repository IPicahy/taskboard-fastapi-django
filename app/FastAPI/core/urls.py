from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    # Подключаем пути вашего основного приложения
    path('', include('web_frontend_django.urls')),
]

# Включаем раздачу пользовательских файлов (media) на сервере разработки Django
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)