@echo off
chcp 65001 >nul
title TaskBoard - Server Manager

:: ============================================================
:: ПРОВЕРКА 1: Установлен ли Python?
:: ============================================================
where python >nul 2>nul
IF %ERRORLEVEL% NEQ 0 (
    echo [ОШИБКА] Python не найден в системе!
    echo Установите Python 3.10+ с сайта https://www.python.org/downloads/
    echo ВАЖНО: При установке поставьте галочку "Add Python to PATH"
    pause
    exit /b 1
)

:: ============================================================
:: ПРОВЕРКА 2: Версия Python (минимум 3.10)
:: ============================================================
for /f "tokens=2 delims= " %%v in ('python --version 2^>^&1') do set PY_VER=%%v
echo [ИНФО] Обнаружен Python %PY_VER%

:: ============================================================
:: ПРОВЕРКА 3: Установлен ли pip?
:: ============================================================
python -m pip --version >nul 2>nul
IF %ERRORLEVEL% NEQ 0 (
    echo [ОШИБКА] pip не найден! Попытка установки...
    python -m ensurepip --upgrade
    IF %ERRORLEVEL% NEQ 0 (
        echo [ОШИБКА] Не удалось установить pip. Переустановите Python с галочкой pip.
        pause
        exit /b 1
    )
)

:: ============================================================
:: АВТОСОЗДАНИЕ ВИРТУАЛЬНОГО ОКРУЖЕНИЯ
:: ============================================================
set VENV=.\.venv\Scripts\activate.bat

IF NOT EXIST "%VENV%" (
    echo ============================================================
    echo [ИНФО] Виртуальное окружение не найдено. Начинаю автоматическую установку...
    echo [ШАГ 1/3] Создание виртуального окружения в папке .venv...
    python -m venv .venv
    IF %ERRORLEVEL% NEQ 0 (
        echo [ОШИБКА] Не удалось создать виртуальное окружение!
        pause
        exit /b 1
    )

    echo [ШАГ 2/3] Активация и обновление пакетного менеджера pip...
    call "%VENV%"
    python -m pip install --upgrade pip

    echo [ШАГ 3/3] Установка библиотек из requirements.txt - это может занять пару минут...
    pip install -r requirements.txt
    IF %ERRORLEVEL% NEQ 0 (
        echo [ОШИБКА] Не удалось установить зависимости! Проверьте интернет-соединение.
        pause
        exit /b 1
    )

    echo [УСПЕХ] Окружение успешно создано и библиотеки установлены!
    echo ============================================================
    timeout /t 3
    cls
)

:CHECK_ENV
IF NOT EXIST ".env" goto SETUP_ENV
goto MENU

:SETUP_ENV
cls
echo [ИНФО] Удаление старых конфигов...
del /s /q .env 2>nul

echo ============================================================
echo       НАСТРОЙКА ПОДКЛЮЧЕНИЯ К БАЗЕ ДАННЫХ
echo ============================================================
echo Выберите пароль от PostgreSQL (пользователь postgres):
echo.
echo   1. Пароль: 1
echo   2. Пароль: admin
echo   3. Ввести свой пароль...
echo.
set /p PW_CHOICE="Ваш выбор (1, 2 или 3): "

if "%PW_CHOICE%"=="1" set DB_PASS=1
if "%PW_CHOICE%"=="2" set DB_PASS=admin
if "%PW_CHOICE%"=="3" (
    echo.
    set /p DB_PASS="Введите ваш пароль: "
)

if not defined DB_PASS (
    echo [ОШИБКА] Неверный выбор или пустой пароль! Попробуйте снова.
    set DB_PASS=
    pause
    goto SETUP_ENV
)

:: Генерируем секретный ключ и записываем .env
echo import secrets > temp_env.py
echo secret = secrets.token_urlsafe(32) >> temp_env.py
echo env_content = f"DATABASE_URL=postgresql://postgres:%DB_PASS%@localhost:5432/taskboard_db\nSECRET_KEY={secret}\nALGORITHM=HS256\nACCESS_TOKEN_EXPIRE_MINUTES=1440\n" >> temp_env.py
echo open('.env', 'w', encoding='ascii', errors='ignore').write(env_content) >> temp_env.py

call "%VENV%"
python temp_env.py
del temp_env.py

echo.
echo [УСПЕХ] Файл .env создан! (Пароль: %DB_PASS%, БД: taskboard_db)
set DB_PASS=
pause
goto MENU

:MENU
cls
echo ============================================================
echo           TaskBoard: Управление проектом
echo ============================================================
echo [ДЛЯ НОВОГО КОМПЬЮТЕРА]: Сначала нажмите [4], затем [2]
echo ------------------------------------------------------------
echo 1. ЗАПУСК: Стартовать серверы (API + Web)
echo 2. БЫСТРАЯ СБОРКА: Создать БД + Базовые роли и Демо-задачи
echo 3. ПОЛНАЯ ПЕРЕУСТАНОВКА ПРОЕКТА (Создать БД + Фейковые данные)
echo 4. НАСТРОЙКИ: Изменить доступы к БД для этого ПК
echo 5. ОПАСНО: Удалить текущую базу данных (DROP DB)
echo 6. ПАМЯТКА: Тестовые аккаунты и инструкция
echo 7. ТЕСТЫ: МЕНЮ ТЕСТИРОВАНИЯ (QA)
echo 8. ОКРУЖЕНИЕ: Пересоздать .venv и обновить библиотеки
echo 9. БИБЛИОТЕКИ: Установить/обновить все зависимости (pip install)
echo 0. Выход
echo ============================================================
set /p CHOICE="Выберите действие (0-9): "

if "%CHOICE%"=="1" goto RUN_SERVERS
if "%CHOICE%"=="2" goto QUICK_SETUP
if "%CHOICE%"=="3" goto FAKE_DATA
if "%CHOICE%"=="4" goto SETUP_ENV
if "%CHOICE%"=="5" goto DROP_DB
if "%CHOICE%"=="6" goto SHOW_MEMO
if "%CHOICE%"=="7" goto RUN_TESTS
if "%CHOICE%"=="8" goto RECREATE_VENV
if "%CHOICE%"=="9" goto INSTALL_DEPS
if "%CHOICE%"=="0" goto EOF

goto MENU

:SHOW_MEMO
cls
echo ============================================================
echo            ПАМЯТКА ТЕСТИРОВЩИКА (Аккаунты)
echo ============================================================
echo [ИНТЕРФЕЙС / САЙТ]
echo Роль          ^| Логин   ^| Пароль  ^| Уровень доступа
echo ------------------------------------------------------------
echo Администратор ^| admin   ^| admin   ^| Полный доступ ко всем задачам и БД сотрудников
echo Менеджер      ^| manager ^| manager ^| Управление задачами своего отдела (Разработка)
echo Сотрудник     ^| user    ^| user    ^| Просмотр и выполнение своих задач
echo.
echo [БАЗА ДАННЫХ PostgreSQL]
echo Хост: localhost  ^|  Порт: 5432  ^|  БД: taskboard_db (по умолчанию)
echo Логин: postgres  ^|  Пароль: Ваш пароль (указанный при настройке пункта 4)
echo.
echo [БЫСТРЫЙ СТАРТ С НУЛЯ НА НОВОМ ПК]:
echo Шаг 1. Жмем [4] - скрипт спросит пароль и создаст чистый конфиг для БД.
echo Шаг 2. Жмем [5] - система удалит старую базу (чтобы избежать конфликтов).
echo Шаг 3. Жмем [2] - скрипт сам создаст базу, миграции и добавит эти 3 роли.
echo Шаг 4. Жмем [1] - запуск серверов. Можно открывать браузер и логиниться!
echo.
echo [ССЫЛКИ ПОСЛЕ ЗАПУСКА]:
echo    Веб-интерфейс (Django):  http://127.0.0.1:8001
echo    API Swagger UI (v1):     http://127.0.0.1:8000/docs/v1
echo    API Swagger UI (v2):     http://127.0.0.1:8000/docs/v2
echo ============================================================
pause
goto MENU

:DROP_DB
echo.
echo [ВНИМАНИЕ] Текущая база данных будет ПОЛНОСТЬЮ УДАЛЕНА!
set /p CONFIRM="Вы уверены, что хотите продолжить? (y/n): "
if /I NOT "%CONFIRM%"=="y" goto MENU
call "%VENV%"
python -m utils.db_manager drop
pause
goto MENU

:RECREATE_VENV
cls
echo ============================================================
echo [ИНФО] Удаление старых виртуальных окружений (venv, .venv)...
echo ============================================================
if exist "venv" rmdir /s /q venv
if exist ".venv" rmdir /s /q .venv
echo [УСПЕХ] Старые окружения удалены!

echo.
echo [ШАГ 1/3] Создание нового виртуального окружения в папке .venv...
python -m venv .venv

echo [ШАГ 2/3] Активация и обновление пакетного менеджера pip...
call "%VENV%"
python -m pip install --upgrade pip

echo [ШАГ 3/3] Установка библиотек из requirements.txt - это может занять пару минут...
pip install -r requirements.txt

echo.
echo [УСПЕХ] Окружение полностью пересоздано и обновлено!
pause
goto MENU

:INSTALL_DEPS
cls
echo ============================================================
echo   УСТАНОВКА / ОБНОВЛЕНИЕ БИБЛИОТЕК (requirements.txt)
echo ============================================================
call "%VENV%"
echo.
echo [ШАГ 1/2] Обновление pip...
python -m pip install --upgrade pip
echo.
echo [ШАГ 2/2] Установка всех зависимостей из requirements.txt...
pip install -r requirements.txt
IF %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ОШИБКА] Не удалось установить зависимости! Проверьте интернет-соединение.
    pause
    goto MENU
)
echo.
echo ============================================================
echo [УСПЕХ] Все библиотеки успешно установлены/обновлены!
echo ============================================================
pause
goto MENU

:QUICK_SETUP
echo.
echo ============================================================
echo [ИНФО] Запуск полной сборки ДЕМО-проекта...
echo ============================================================
call "%VENV%"

echo.
echo [ШАГ 1/4] Проверка подключения к PostgreSQL...
python -c "import os, sys; lines=open('.env','r').readlines(); env={l.split('=',1)[0].strip():l.split('=',1)[1].strip() for l in lines if '=' in l and not l.startswith('#')}; url=env.get('DATABASE_URL',''); base=url.rsplit('/',1)[0]+'/postgres'; exec('from sqlalchemy import create_engine, text'); e=create_engine(base, isolation_level='AUTOCOMMIT'); c=e.connect(); c.execute(text('SELECT 1')); c.close(); print('[УСПЕХ] PostgreSQL доступен!')"
IF %ERRORLEVEL% NEQ 0 (
    echo [ОШИБКА] Не удалось подключиться к PostgreSQL!
    echo Проверьте:
    echo   1. Служба PostgreSQL запущена (Win+R ^> services.msc ^> postgresql)
    echo   2. Пароль в файле .env совпадает с паролем от PostgreSQL
    echo   3. PostgreSQL слушает порт 5432
    echo.
    echo Совет: Нажмите [4] в главном меню, чтобы перенастроить доступы.
    pause
    goto MENU
)

echo [ШАГ 2/4] Создание базы данных (если не существует)...
python -m utils.db_manager create
IF %ERRORLEVEL% NEQ 0 (
    echo [ОШИБКА] Не удалось создать базу данных!
    pause
    goto MENU
)

echo [ШАГ 3/4] Применение системных миграций Django...
python app\FastAPI\manage.py migrate

echo [ШАГ 4/4] Инициализация бизнес-логики (отделы, роли, демо-задачи)...
python -m utils.initialize_db
IF %ERRORLEVEL% NEQ 0 (
    echo [ОШИБКА] Не удалось инициализировать данные!
    pause
    goto MENU
)

echo.
echo ============================================================
echo [УСПЕХ] Проект полностью собран и готов к запуску!
echo Нажмите [1] в главном меню для старта серверов.
echo ============================================================
pause
goto MENU

:FAKE_DATA
echo.
echo [ИНФО] Запуск генерации массивных фейковых данных...
call "%VENV%"

echo [ШАГ 1/3] Создание базы данных (если не существует)...
python -m utils.db_manager create

echo [ШАГ 2/3] Применение системных миграций Django...
python app\FastAPI\manage.py migrate

echo [ШАГ 3/3] Генерация данных (100 пользователей + 1000 задач)...
python -m utils.populate_db_faker
pause
goto MENU

:RUN_SERVERS
echo.
call "%VENV%"

:: Проверяем, что .env существует перед запуском
IF NOT EXIST ".env" (
    echo [ОШИБКА] Файл .env не найден! Сначала настройте проект через пункт [4].
    pause
    goto MENU
)

echo [ЗАПУСК] FastAPI Сервер (Бэкенд API) на порту 8000...
start "FastAPI" cmd /c "call "%VENV%" && uvicorn app.FastAPI.main:app --host 127.0.0.1 --port 8000 --reload"

echo [ЗАПУСК] Django Сервер (Интерфейс SSR + Продвинутая Админка) на порту 8001...
start "Django" cmd /c "call "%VENV%" && python app\FastAPI\manage.py runserver 127.0.0.1:8001"

echo.
echo ============================================================
echo [УСПЕХ] Оба сервера запущены в отдельных окнах!
echo.
echo    Веб-интерфейс:  http://127.0.0.1:8001
echo    API Swagger:     http://127.0.0.1:8000/docs/v1
echo ============================================================
pause
goto MENU

:RUN_TESTS
cls
echo ============================================================
echo                     МЕНЮ ТЕСТИРОВАНИЯ
echo ============================================================
echo 1. Полный цикл (FastAPI + Selenium UI) с генерацией данных
echo    ВНИМАНИЕ: Сервер (пункт 1) должен быть запущен на порту 8001!
echo 2. Только API тесты (FastAPI)
echo 3. Только UI тесты (Selenium)
echo 4. Назад в главное меню
echo ============================================================
set /p TEST_CHOICE="Выберите действие (1-4): "

if "%TEST_CHOICE%"=="1" goto RUN_ALL_TESTS
if "%TEST_CHOICE%"=="2" goto RUN_FASTAPI_TESTS
if "%TEST_CHOICE%"=="3" goto RUN_SELENIUM_TESTS
if "%TEST_CHOICE%"=="4" goto MENU
goto RUN_TESTS

:RUN_ALL_TESTS
echo.
echo [ИНФО] Подготовка базы данных перед тестами...
call "%VENV%"
echo Удаление таблиц и применение миграций...
python -m utils.db_manager create >nul 2>nul
python app\FastAPI\manage.py migrate >nul 2>nul
python -m utils.populate_db_faker
echo.
echo [ИНФО] Запуск всех автотестов (FastAPI + UI Selenium)...
pytest tests/ -v
pause
goto RUN_TESTS

:RUN_FASTAPI_TESTS
echo.
echo [ИНФО] Подготовка базы данных перед тестами...
call "%VENV%"
python -m utils.db_manager create >nul 2>nul
python app\FastAPI\manage.py migrate >nul 2>nul
python -m utils.populate_db_faker
echo.
echo [ИНФО] Запуск только FastAPI тестов...
pytest tests/FastAPI/ -v
pause
goto RUN_TESTS

:RUN_SELENIUM_TESTS
echo.
echo [ИНФО] Подготовка базы данных перед тестами...
call "%VENV%"
python -m utils.db_manager create >nul 2>nul
python app\FastAPI\manage.py migrate >nul 2>nul
python -m utils.populate_db_faker
echo.
echo [ИНФО] Запуск только Selenium UI тестов...
pytest tests/Selenium/ -v
pause
goto RUN_TESTS