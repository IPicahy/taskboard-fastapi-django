from django.contrib import admin
from django.utils.html import format_html
from web_frontend_django.models import Task

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('id_task', 'title', 'status_colored', 'priority', 'deadline', 'department', 'created_at')
    list_filter = ('status', 'priority', 'department')
    search_fields = ('title', 'description')
    list_editable = ('priority',)  # Можно менять приоритет не заходя в задачу
    date_hierarchy = 'deadline'  # Навигация по датам (сверху списка)
    list_per_page = 20

    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'description', 'department')
        }),
        ('Статус и Сроки', {
            'fields': ('status', 'priority', 'deadline', 'created_at'),
            'classes': ('collapse',)  # Можно сворачивать секцию
        }),
    )

    # Кастомная подсветка статусов для красоты
    @admin.display(description="Статус")
    def status_colored(self, obj):
        colors = {
            'новая': 'blue', 'в процессе': 'orange',
            'завершена': 'green', 'просрочена': 'red'
        }
        return format_html(
            '<span style="color: white; background-color: {}; padding: 3px 8px; border-radius: 12px; font-weight: bold;">{}</span>',
            colors.get(obj.status, 'grey'), obj.status
        )
