from pydantic import BaseModel, ConfigDict
from pydantic import Field

class DepartmentCreate(BaseModel):
    name: str = Field(..., description="Название отдела. Пример: 'Отдел разработки'")
    description: str = Field("", description="Описание отдела. Пример: 'Ответственен за разработку и поддержку программного обеспечения.'")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Отдел разработки",
                "description": "Ответственен за разработку и поддержку программного обеспечения."
            }
        }
    )

class DepartmentRead(DepartmentCreate):
    id_department: int = Field(..., description="Уникальный идентификатор отдела. Пример: 1")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id_department": 1,
                "name": "Отдел разработки",
                "description": "Ответственен за разработку и поддержку программного обеспечения."
            }
        }
    )

class DepartmentUpdate(BaseModel):
    name: str = Field(None, description="Новое название отдела. Пример: 'Отдел разработки и тестирования'")
    description: str = Field(None, description="Новое описание отдела. Пример: 'Ответственен за разработку, тестирование и поддержку ПО.'")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Отдел разработки и тестирования",
                "description": "Ответственен за разработку, тестирование и поддержку ПО."
            }
        }
    )