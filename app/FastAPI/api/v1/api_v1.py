from fastapi import APIRouter
from .api_auth_router import auth_router
from .api_users_router import users_router
from .api_department_router import department_router
from .api_task_router import task_router
from .api_category_router import category_router
from .api_reports_router import reports_router

app_v1 = APIRouter(prefix="/api/v1")

app_v1.include_router(auth_router)
app_v1.include_router(users_router)
app_v1.include_router(department_router)
app_v1.include_router(task_router)
app_v1.include_router(category_router)
app_v1.include_router(reports_router)