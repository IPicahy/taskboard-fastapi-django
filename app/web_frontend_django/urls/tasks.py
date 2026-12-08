from django.urls import path
from web_frontend_django import views

urlpatterns = [
    path('create/', views.create_task_action, name='create_task_action'),
    path('edit/<int:task_id>/', views.edit_task_action, name='edit_task_action'),
    path('delete/<int:task_id>/', views.delete_task_action, name='delete_task_action'),
    path('update_status/<int:task_id>/', views.update_status_action, name='update_status_action'),

    # Новые маршруты для работы с модальным окном задачи
    path('add_comment/<int:task_id>/', views.add_comment_action, name='add_comment_action'),
    path('toggle_pin/<int:task_id>/', views.toggle_pin_action, name='toggle_pin_action'),
    path('toggle_pin_comment/<int:comment_id>/<int:task_id>/', views.toggle_pin_comment, name='toggle_pin_comment'),
    path('upload_file/<int:task_id>/', views.upload_file_action, name='upload_file_action'),
    path('download_file/<int:file_id>/', views.download_task_file, name='download_task_file'),
    path('assign_user/<int:task_id>/', views.assign_user_action, name='assign_user_action'),
    path('unassign_user/<int:task_id>/<str:user_login>/', views.unassign_user_action, name='unassign_user_action'),
]