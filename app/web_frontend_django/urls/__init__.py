from django.urls import path, include
from web_frontend_django import views

from web_frontend_django.views.employees import edit_employee_action, department_list, delete_employee_action
from web_frontend_django.views.departments import create_department_action, edit_department_action, delete_department_action

urlpatterns = [
    # Главная страница
    path('', views.index_view, name='index'),

    # Подключаем разбитые маршруты из отдельных файлов
    path('auth/', include('web_frontend_django.urls.auth')),
    path('tasks/', include('web_frontend_django.urls.tasks')),
    path('departments/', include('web_frontend_django.urls.departments')),

    # Управление сотрудниками (осталось в основном файле, так как для них нет отдельного urls_employees.py)
    path('employees/edit/<str:login>/', views.edit_employee_action, name='edit_employee_action'),
    path('employees/delete/<str:login>/', views.delete_employee_action, name='delete_employee_action'),
    path('download_file/<int:file_id>/', views.download_task_file, name='download_task_file'),
    
    # Действия с отделами
    path('departments/create/', create_department_action, name='create_department_action'),
    path('departments/edit/<int:department_id>/', edit_department_action, name='edit_department_action'),
    path('departments/delete/<int:department_id>/', delete_department_action, name='delete_department_action'),
    
    # Отчеты
    path('reports/staff_excel/', views.download_staff_excel_action, name='download_staff_excel'),
    path('reports/tasks_excel/', views.download_tasks_excel_action, name='download_tasks_excel'),
    path('reports/tasks_word/', views.download_tasks_word_action, name='download_tasks_word'),
]