# TaskBoard — Система управления производственными задачами

Клиент-серверная информационная система (АРМ) для распределения и контроля производственных задач предприятия.  
Бэкенд реализован на **FastAPI** (REST API с версионированием v1/v2), фронтенд — на **Django** (SSR, Kanban-доска).

---

## Стек технологий

| Компонент         | Технология                |
|-------------------|---------------------------|
| Язык              | Python 3.10+              |
| Backend API       | FastAPI 0.123+            |
| Frontend (SSR)    | Django 6.0+               |
| ORM               | SQLModel / SQLAlchemy     |
| СУБД              | PostgreSQL                |
| Аутентификация    | JWT (python-jose)         |
| Хеширование       | Argon2 (argon2-cffi)      |
| Тестирование      | pytest, Selenium          |
| Отчёты            | openpyxl, python-docx     |

---

## Быстрый старт (Windows)

### Предварительные требования
1. **Python 3.10+** — [python.org](https://www.python.org/downloads/) (галочка `Add Python to PATH`)
2. **PostgreSQL** — [postgresql.org](https://www.postgresql.org/download/windows/) (запомните пароль от пользователя `postgres`)

### Пошаговая инструкция для сборки и запуска (через start.bat)

Для полного развертывания и тестирования проекта с нуля выполните следующую цепочку действий в `start.bat`:

1. **[8] ОКРУЖЕНИЕ**: Создаст чистое виртуальное окружение `.venv` и установит все зависимости.
2. **[4] НАСТРОЙКИ**: Поможет настроить подключение к БД (можно задать свой пароль от PostgreSQL или выбрать готовый).
3. **[2] БЫСТРАЯ СБОРКА**: Создаст базу данных, применит миграции и добавит 3 базовые роли.
4. **[3] СТРЕСС-ТЕСТ**: Сгенерирует фейковые данные (100 сотрудников, 1000 задач) для теста производительности.
5. **[1] ЗАПУСК**: Запустит оба сервера (FastAPI на порту 8000 и Django на порту 8001).
6. **[7] ТЕСТЫ**: Проведет автоматическое QA тестирование проекта (для UI-тестов серверы уже должны быть запущены).

*После запуска веб-интерфейс будет доступен по адресу:* http://127.0.0.1:8001

### Запуск вручную

```bash
# 1. Создать и активировать окружение
python -m venv .venv
.\.venv\Scripts\activate

# 2. Установить зависимости
pip install -r requirements.txt

# 3. Создать файл .env в корне проекта
# DATABASE_URL=postgresql://postgres:ВАШ_ПАРОЛЬ@localhost:5432/taskboard_db
# SECRET_KEY=ваш-секретный-ключ
# ALGORITHM=HS256
# ACCESS_TOKEN_EXPIRE_MINUTES=1440

# 4. Создать БД и заполнить данными
python -m utils.db_manager create
python app\FastAPI\manage.py migrate
python -m utils.initialize_db

# 5. Запустить серверы (в двух терминалах)
uvicorn app.FastAPI.main:app --host 127.0.0.1 --port 8000 --reload
python app\FastAPI\manage.py runserver 127.0.0.1:8001
```

---

## Тестовые аккаунты

| Роль           | Логин     | Пароль    | Доступ                                    |
|----------------|-----------|-----------|-------------------------------------------|
| Администратор  | `admin`   | `admin`   | Полный доступ: БД сотрудников, отделы     |
| Менеджер       | `manager` | `manager` | Управление задачами своего отдела          |
| Сотрудник      | `user`    | `user`    | Просмотр и выполнение своих задач          |

---

## Ссылки после запуска

| Сервис                      | URL                                    |
|-----------------------------|----------------------------------------|
| Веб-интерфейс (Django)      | http://127.0.0.1:8001                  |
| Swagger UI — API v1         | http://127.0.0.1:8000/docs/v1          |
| Swagger UI — API v2         | http://127.0.0.1:8000/docs/v2          |
| ReDoc — API v1              | http://127.0.0.1:8000/redoc/v1         |
| ReDoc — API v2              | http://127.0.0.1:8000/redoc/v2         |

---

## Структура проекта

```
TaskBoard/
├── app/
│   ├── FastAPI/                        # Backend API
│   │   ├── api/
│   │   │   ├── v1/                     # Эндпоинты API v1
│   │   │   │   ├── api_auth_router.py
│   │   │   │   ├── api_users_router.py
│   │   │   │   ├── api_task_router.py
│   │   │   │   ├── api_department_router.py
│   │   │   │   ├── api_category_router.py
│   │   │   │   └── api_reports_router.py
│   │   │   └── v2/                     # Эндпоинты API v2 (пагинация, фильтрация)
│   │   ├── controllers/                # Бизнес-логика
│   │   │   ├── auth_controller.py
│   │   │   ├── users_controller.py
│   │   │   ├── task_controller.py
│   │   │   ├── department_controller.py
│   │   │   └── category_controller.py
│   │   ├── core/                       # Конфигурация, безопасность
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── settings.py            # Django settings
│   │   ├── db/                         # Подключение к БД
│   │   │   ├── database.py
│   │   │   └── session.py
│   │   ├── models/                     # SQLModel-модели (9 таблиц)
│   │   │   └── __init__.py
│   │   ├── schemas/                    # Pydantic-схемы валидации
│   │   ├── main.py                     # Точка входа FastAPI
│   │   └── manage.py                   # Django manage.py
│   │
│   └── web_frontend_django/            # Frontend (Django SSR)
│       ├── admin/                      # Django Admin
│       ├── forms/                      # Формы валидации
│       ├── models/                     # Django-модели
│       ├── urls/                       # Маршрутизация
│       ├── views/                      # Представления
│       ├── templates/                  # HTML-шаблоны
│       └── static/                     # CSS, JS, изображения
│
├── tests/                              # Автоматизированное тестирование
│   ├── FastAPI/                        # Интеграционные API тесты
│   │   ├── conftest.py                 # Фикстуры (in-memory БД, TestClient)
│   │   ├── test_auth.py                # Тесты авторизации
│   │   └── test_tasks.py               # Тесты логики задач
│   │
│   └── Selenium/                       # Сквозные UI тесты (E2E)
│       ├── pages/                      # Паттерн Page Object Model (POM)
│       ├── conftest.py                 # Настройки браузера (Fallback: Chrome->Opera->Edge)
│       ├── test_auth.py                # UI тесты входа в систему
│       └── test_tasks.py               # UI тесты создания задач
│
├── utils/                              # Утилиты управления
│   ├── db_manager.py                   # Создание / удаление БД
│   ├── initialize_db.py                # Демо-данные (3 роли)
│   └── populate_db_faker.py            # Стресс-тест (100 юзеров + 1000 задач)
│
├── scripts/                            # Вспомогательные скрипты
│   └── test_deploy.py                  # Скрипт проверки развертывания
│
├── alembic/                            # Миграции Alembic
├── .env                                # Переменные окружения (не в git!)
├── requirements.txt                    # Зависимости Python
├── pytest.ini                          # Конфигурация pytest
├── start.bat                           # Менеджер проекта (Windows)
└── README.md
```

---

## API — Основные эндпоинты

### Аутентификация
| Метод  | Эндпоинт             | Описание                   |
|--------|-----------------------|----------------------------|
| POST   | `/api/v1/auth/login`  | Вход, получение JWT-токена |
| GET    | `/api/v1/auth/me`     | Профиль текущего пользователя |

### Пользователи
| Метод  | Эндпоинт                    | Роль           |
|--------|------------------------------|----------------|
| GET    | `/api/v1/user-profiles`      | admin, manager |
| POST   | `/api/v1/user-profiles`      | admin          |
| PUT    | `/api/v1/user-profiles/{login}` | admin, manager |
| DELETE | `/api/v1/user-profiles/{login}` | admin          |

### Задачи
| Метод  | Эндпоинт                    | Роль                  |
|--------|------------------------------|-----------------------|
| GET    | `/api/v1/tasks`              | все авторизованные    |
| POST   | `/api/v1/tasks`              | admin, manager        |
| PUT    | `/api/v1/tasks/{id}`         | admin, manager        |
| DELETE | `/api/v1/tasks/{id}`         | admin                 |

### Отделы
| Метод  | Эндпоинт                        | Роль  |
|--------|----------------------------------|-------|
| GET    | `/api/v1/departments`            | все   |
| POST   | `/api/v1/departments`            | admin |
| DELETE | `/api/v1/departments/{id}`       | admin |

### Отчёты (v1)
| Метод  | Эндпоинт                        | Формат     |
|--------|----------------------------------|------------|
| GET    | `/api/v1/reports/excel`          | XLSX       |
| GET    | `/api/v1/reports/word`           | DOCX       |

---

## Тестирование

Проект использует два независимых контура тестирования: быстрые API-тесты и визуальные E2E-тесты.

```bash
# Активировать окружение
.\.venv\Scripts\activate

# 1. API-тесты (FastAPI)
pytest tests/FastAPI/ -v

# 2. UI-тесты (Selenium)
# ВНИМАНИЕ: Сервер (пункт 1 в меню) должен быть запущен на порту 8001!
# Тесты запускаются визуально, с умным поиском браузера (Chrome -> Opera -> Edge)
pytest tests/Selenium/ -v

# 3. Запуск всех тестов
pytest tests/ -v
```

Самый простой способ запустить тесты — выбрать пункт `[7] ТЕСТЫ` в `start.bat`.

---

## Безопасность

- **Аутентификация:** JWT-токены (Access Token, срок жизни 24 часа)
- **Авторизация:** RBAC — `admin`, `manager`, `employee`
- **Хеширование паролей:** Argon2 (через `argon2-cffi`)
- **Защита от CSRF:** Встроенная защита Django
- **Хранение секретов:** Файл `.env` (не включается в git)
- **Django не имеет прямого доступа к PostgreSQL** — работает только через API

---

## Меню start.bat

| Пункт | Действие                                          |
|-------|---------------------------------------------------|
| 1     | Запуск серверов (FastAPI + Django)                 |
| 2     | Быстрая сборка: создать БД + демо-данные          |
| 3     | Стресс-тест: 100 пользователей + 1000 задач       |
| 4     | Настройки: изменить пароль БД                      |
| 5     | Удалить базу данных (DROP DB)                      |
| 6     | Памятка: тестовые аккаунты и инструкция            |
| 7     | Прогон автотестов (Backend / UI / Все)             |
| 8     | Пересоздать .venv и обновить библиотеки            |
| 9     | Выход                                              |
