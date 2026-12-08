# app/main.py
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html
from .api.v1.api_v1 import app_v1
from .api.v2.api_v2 import app_v2

# Основное приложение (отключаем стандартные /docs и /openapi.json)
app = FastAPI(
    title="Система учета производственных задач",
    description="📌 Выберите версию API:<br>• [Swagger v1](/docs/v1) | [ReDoc v1](/redoc/v1)<br>• [Swagger v2](/docs/v2) | [ReDoc v2](/redoc/v2)",
    version="2.0.0",
    docs_url=None,      # Отключаем стандартные
    redoc_url=None,
    openapi_url=None
)

# Подключаем роутеры v1 и v2 (префиксы /api/v1 и /api/v2 уже заданы внутри api_v1.py / api_v2.py)
app.include_router(app_v1)
app.include_router(app_v2)


# === Вспомогательная функция: фильтрация OpenAPI-схемы по префиксу ===
def _filter_openapi_by_prefix(openapi: dict, prefix: str) -> dict:
    """Возвращает копию схемы, оставляя только пути, начинающиеся с префикса."""
    filtered = openapi.copy()
    filtered["paths"] = {
        path: info for path, info in openapi.get("paths", {}).items()
        if path.startswith(prefix)
    }
    return filtered


# === OpenAPI-схемы для каждой версии ===
@app.get("/openapi/v1.json", include_in_schema=False)
async def openapi_v1():
    full_schema = app.openapi()
    return JSONResponse(_filter_openapi_by_prefix(full_schema, "/api/v1"))

@app.get("/openapi/v2.json", include_in_schema=False)
async def openapi_v2():
    full_schema = app.openapi()
    return JSONResponse(_filter_openapi_by_prefix(full_schema, "/api/v2"))


# === Документация для v1 ===
@app.get("/docs/v1", response_class=HTMLResponse, include_in_schema=False)
async def swagger_ui_v1():
    return get_swagger_ui_html(
        openapi_url="/openapi/v1.json",
        title="API v1 — Swagger UI",
        swagger_favicon_url="https://fastapi.tiangolo.com/img/favicon.png",
    )

@app.get("/redoc/v1", response_class=HTMLResponse, include_in_schema=False)
async def redoc_ui_v1():
    return get_redoc_html(
        openapi_url="/openapi/v1.json",
        title="API v1 — ReDoc",
        redoc_favicon_url="https://fastapi.tiangolo.com/img/favicon.png",
    )


# === Документация для v2 ===
@app.get("/docs/v2", response_class=HTMLResponse, include_in_schema=False)
async def swagger_ui_v2():
    return get_swagger_ui_html(
        openapi_url="/openapi/v2.json",
        title="API v2 — Swagger UI",
        swagger_favicon_url="https://fastapi.tiangolo.com/img/favicon.png",
    )

@app.get("/redoc/v2", response_class=HTMLResponse, include_in_schema=False)
async def redoc_ui_v2():
    return get_redoc_html(
        openapi_url="/openapi/v2.json",
        title="API v2 — ReDoc",
        redoc_favicon_url="https://fastapi.tiangolo.com/img/favicon.png",
    )


# === Перенаправление с корня на документацию v1 ===
@app.get("/", include_in_schema=False)
async def root_redirect():
    return RedirectResponse(url="/docs/v1", status_code=302)