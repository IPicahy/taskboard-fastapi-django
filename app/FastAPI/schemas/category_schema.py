from pydantic import BaseModel, ConfigDict
from pydantic import Field

class CategoryCreated(BaseModel):
    title_category: str = Field(..., description="Название категории задач. Пример: 'Разработка ПО'")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title_category": "Разработка ПО"
            }
        }
    )