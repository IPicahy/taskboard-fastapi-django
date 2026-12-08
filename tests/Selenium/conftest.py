import os
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions

BASE_URL = "http://127.0.0.1:8001"

@pytest.fixture
def browser():
    driver = None
    
    # 1. Попытка запуска Chrome (видимый режим "на глазах")
    try:
        options = ChromeOptions()
        options.add_argument("--window-size=1920,1080")
        options.add_argument('--incognito')
        prefs = {"credentials_enable_service": False, "profile.password_manager_enabled": False}
        options.add_experimental_option("prefs", prefs)
        options.add_argument("--disable-features=PasswordLeakDetection")
        
        # Запуск БЕЗ headless, чтобы браузер открывался на экране
        driver = webdriver.Chrome(options=options)
    except Exception as e:
        print(f"\n[INFO] Chrome не запущен: {e}")

    # 2. Попытка запуска Opera
    if driver is None:
        try:
            # Ищем Opera и Opera GX в стандартных папках Windows
            opera_paths = [
                os.path.expandvars(r"%LOCALAPPDATA%\Programs\Opera\launcher.exe"),
                os.path.expandvars(r"%LOCALAPPDATA%\Programs\Opera GX\launcher.exe"),
                r"C:\Program Files\Opera\launcher.exe",
                r"C:\Program Files\Opera GX\launcher.exe"
            ]
            opera_exe = None
            for path in opera_paths:
                if os.path.exists(path):
                    opera_exe = path
                    break
            
            if opera_exe:
                options = ChromeOptions()
                options.binary_location = opera_exe
                options.add_argument("--window-size=1920,1080")
                options.add_argument('--incognito')
                driver = webdriver.Chrome(options=options)
            else:
                print("\n[INFO] Opera не найдена в системных папках.")
        except Exception as e:
            print(f"\n[INFO] Ошибка при запуске Opera: {e}")

    # 3. Попытка запуска Edge (запасной вариант, есть на всех Windows)
    if driver is None:
        try:
            options = EdgeOptions()
            options.add_argument("--window-size=1920,1080")
            options.add_argument('--inprivate')
            driver = webdriver.Edge(options=options)
        except Exception as e:
            print(f"\n[INFO] Edge не запущен: {e}")

    if driver is None:
        pytest.fail("ОШИБКА: Не удалось запустить ни Chrome, ни Opera, ни Edge.")

    # Разворачиваем браузер на весь экран для наглядности
    driver.maximize_window()
    driver.implicitly_wait(5)
    
    yield driver
    
    # После завершения каждого теста окно будет закрываться
    driver.quit()

@pytest.fixture
def base_url():
    return BASE_URL

@pytest.fixture
def login_page(browser):
    from tests.Selenium.pages.login_page import LoginPage
    return LoginPage(browser)

@pytest.fixture
def dashboard_page(browser):
    from tests.Selenium.pages.dashboard_page import DashboardPage
    return DashboardPage(browser)

@pytest.fixture
def task_form_page(browser):
    from tests.Selenium.pages.task_form_page import TaskFormPage
    return TaskFormPage(browser)

@pytest.fixture
def employees_page(browser):
    from tests.Selenium.pages.employees_page import EmployeesPage
    return EmployeesPage(browser)

@pytest.fixture
def departments_page(browser):
    from tests.Selenium.pages.departments_page import DepartmentsPage
    return DepartmentsPage(browser)

@pytest.fixture
def task_detail_page(browser):
    from tests.Selenium.pages.task_detail_page import TaskDetailPage
    return TaskDetailPage(browser)
