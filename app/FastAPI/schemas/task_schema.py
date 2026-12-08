from pydantic import BaseModel, ConfigDict, field_validator
from datetime import date, datetime
from typing import Optional, List
from pydantic import Field

class TaskCreate(BaseModel):
    title: str = Field(..., description="Краткое название задачи. Пример: 'Написать отчет по проекту'")
    description: Optional[str] = Field(None, description="Подробное описание задачи. Пример: 'Собрать данные за квартал и подготовить аналитический отчет.'")
    status: str = Field(..., description="Текущий статус задачи. Допустимые значения: 'новая', 'в процессе', 'на проверке', 'завершена', 'просрочена'")
    priority: str = Field(..., description="Приоритет задачи. Допустимые значения: 'низкая', 'средняя', 'высокая', 'критическая'")
    deadline: Optional[date] = Field(None, description="Плановая дата выполнения задачи. Пример: '2025-12-31'")
    department_id: Optional[int] = Field(None, description="ID отдела, для которого создана задача. Допустимые значения: 1, 2, 3")
    assigned_to_logins: Optional[List[str]] = Field(None, description="Список логинов пользователей, которым назначена задача. Пример: ['ivanov', 'petrov']")
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Написать отчет по проекту",
                "description": "Собрать данные за квартал и подготовить аналитический отчет.",
                "status": "новая",
                "priority": "высокая",
                "deadline": "2025-12-31",
                "department_id": 1,
                "assigned_to_logins": ["ivanov", "petrov"]
            }
        }
    )
   # @field_validator('department_id')
   # def department_id_complexity(cls, v):
   #     arr = [1, 2, 3]
   #     if v is not None and v not in arr:
   #         raise ValueError('ID отдела должен быть 1, 2 или 3')
   #     return v

class TaskRead(TaskCreate):
    id_task: int = Field(..., description="Уникальный идентификатор задачи. Пример: 1")
    created_at: datetime = Field(..., description="Дата и время создания задачи. Пример: '2025-12-08T10:00:00Z'")
    completed_at: Optional[datetime] = Field(None,
                                             description="Дата и время завершения задачи. Пример: '2025-12-09T15:30:00Z'")
    assigned_users_list: List[str] = Field(default=[],
                                           description="Список логинов пользователей, назначенных на задачу.")

    # === НОВЫЕ ПОЛЯ ===
    comments: list = []
    files: list = []
    is_pinned: bool = False
    department: Optional[dict] = None
    # ==================

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id_task": 1,
                "title": "Написать отчет по проекту",
                "description": "Собрать данные за квартал и подготовить аналитический отчет.",
                "status": "новая",
                "priority": "высокая",
                "deadline": "2025-12-31",
                "department_id": 1,
                "assigned_to_logins": ["ivanov", "petrov"],
                "assigned_users_list": ["ivanov", "petrov"],
                "created_at": "2025-12-08T10:00:00Z",
                "completed_at": None,
                "comments": [],
                "files": []
            }
        }
    )

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, description="Новое название задачи. Пример: 'Обновленный заголовок задачи'")
    description: Optional[str] = Field(None, description="Новое описание задачи. Пример: 'Обновленное описание задачи.'")
    status: Optional[str] = Field(None, description="Новый статус задачи. Допустимые значения: 'новая', 'в процессе', 'на проверке', 'завершена', 'просрочена'")
    priority: Optional[str] = Field(None, description="Новый приоритет задачи. Допустимые значения: 'низкая', 'средняя', 'высокая', 'критическая'")
    deadline: Optional[date] = Field(None, description="Новая плановая дата выполнения. Пример: '2025-12-25'")
    assigned_to_logins: Optional[List[str]] = Field(None, description="Новый список логинов пользователей, которым назначена задача.")
    department_id: Optional[int] = Field(None, description="Новый ID отдела. Допустимые значения: 1, 2, 3")
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Обновленный заголовок задачи",
                "status": "в процессе",
                "assigned_to_logins": ["ivanov"]
            }
        }
    )

class TaskAssignmentRequest(BaseModel):
    """
    Схема для запроса на назначение задачи или создание новой персональной задачи.
    """
    id_task: Optional[int] = Field(None, description="ID существующей задачи для назначения. Если не указан, будет создана новая задача.")
    assigned_to: str = Field(..., description="Логин сотрудника, которому назначается задача.")
    title: Optional[str] = Field(None, description="Название новой задачи (если создается).")
    description: Optional[str] = Field(None, description="Описание новой задачи (если создается).")
    status: Optional[str] = Field("новая", description="Статус новой задачи (если создается). Допустимые значения: 'новая', 'в процессе', 'на проверке', 'завершена', 'просрочена'")
    priority: Optional[str] = Field("средняя", description="Приоритет новой задачи (если создается). Допустимые значения: 'низкая', 'средняя', 'высокая', 'критическая'")
    deadline: Optional[date] = Field(None, description="Плановая дата выполнения новой задачи (если создается). Пример: '2025-12-31'")
    department_id: Optional[int] = Field(None, description="ID отдела для новой задачи (если создается). Допустимые значения: 1, 2, 3")

    @field_validator('status')
    def validate_status(cls, v):
        allowed_statuses = ["новая", "в процессе", "на проверке", "завершена", "просрочена"]
        if v and v not in allowed_statuses:
            raise ValueError(f'Статус должен быть одним из: {allowed_statuses}')
        return v

    @field_validator('priority')
    def validate_priority(cls, v):
        allowed_priorities = ["низкая", "средняя", "высокая", "критическая"]
        if v and v not in allowed_priorities:
            raise ValueError(f'Приоритет должен быть одним из: {allowed_priorities}')
        return v

    @field_validator('department_id')
    def validate_department_id(cls, v):
        if v is not None and v not in [1, 2, 3]:
            raise ValueError('ID отдела должен быть 1, 2 или 3')
        return v

