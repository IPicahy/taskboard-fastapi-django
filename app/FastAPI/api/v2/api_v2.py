from fastapi import APIRouter
from .api_auth_router import auth_router
from .api_users_router import users_router
from .api_department_router import department_router
from .api_task_router import task_router
from .api_category_router import category_router

app_v2 = APIRouter(prefix="/api/v2")  # ← ВАЖНО: префикс здесь!

app_v2.include_router(auth_router)
app_v2.include_router(users_router)
app_v2.include_router(department_router)
app_v2.include_router(task_router)
app_v2.include_router(category_router)