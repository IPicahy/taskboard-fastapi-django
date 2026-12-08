from django.db import models
from .department import Department

class AppUser(models.Model):
    login = models.CharField(max_length=255, primary_key=True, verbose_name="Логин")
    password_hash = models.CharField(max_length=255, db_column='password', verbose_name="Хеш пароля")
    role = models.CharField(max_length=50, verbose_name="Роль")
    first_name = models.CharField(max_length=50, verbose_name="Имя")
    last_name = models.CharField(max_length=50, verbose_name="Фамилия")
    email = models.EmailField(verbose_name="Email")
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, db_column='department_id', verbose_name="Отдел")

    class Meta:
        db_table = 'users'
        managed = False
