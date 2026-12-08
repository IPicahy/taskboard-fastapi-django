from django.db import models
from .department import Department

class Task(models.Model):
    id_task = models.AutoField(primary_key=True)
    title = models.CharField(max_length=200, verbose_name="Название задачи")
    description = models.TextField(blank=True, null=True, verbose_name="Описание задачи")
    status = models.CharField(max_length=20, default="новая", verbose_name="Статус")
    priority = models.CharField(max_length=20, default="средний", verbose_name="Приоритет")
    deadline = models.DateField(verbose_name="Срок выполнения")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    department = models.ForeignKey(Department, on_delete=models.CASCADE, db_column='department_id', verbose_name="Отдел")

    class Meta:
        db_table = 'tasks'
        managed = False

# НОВАЯ МОДЕЛЬ ИСТОРИИ
class TaskHistory(models.Model):
    id_history = models.AutoField(primary_key=True)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, db_column='task_id')
    changed_by = models.CharField(max_length=255)
    changed_at = models.DateTimeField()
    change_summary = models.TextField()
    old_description = models.TextField(blank=True, null=True)
    new_description = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'task_history'
        managed = False
