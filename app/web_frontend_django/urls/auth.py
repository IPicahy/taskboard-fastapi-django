from django.urls import path
from web_frontend_django import views

urlpatterns = [
    path('login/', views.login_action, name='login_action'),
    path('logout/', views.logout_action, name='logout_action'),
]