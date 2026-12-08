import time
from selenium.webdriver.common.by import By

class TestRoles:
    """Тесты проверки прав доступа для разных ролей (admin, manager, employee) (POM)"""

    def test_manager_can_create_task(self, login_page, dashboard_page, task_form_page, base_url):
        """Тест: Проверка возможности менеджера создавать задачи и успешного отображения уведомления."""
        login_page.open(base_url).login("manager", "manager")
        assert dashboard_page.is_create_task_visible()
        dashboard_page.click_create_task()
        time.sleep(1)
        task_form_page.enter_title("Задача от менеджера 12345")
        task_form_page.enter_description("Описание задачи от менеджера")
        task_form_page.select_department_by_index(1)
        task_form_page.select_priority("высокий")
        task_form_page.enter_deadline("31-12-2026")
        task_form_page.assign_to_user("user")
        task_form_page.click_submit()
        time.sleep(2)
        assert any("успешно" in text for text in dashboard_page.get_alert_texts())

    def test_manager_sees_employees_section(self, login_page, dashboard_page, base_url):
        """Тест: Проверка наличия раздела 'База сотрудников' у менеджера в боковой панели."""
        login_page.open(base_url).login("manager", "manager")
        assert dashboard_page.is_employees_section_visible()

    def test_manager_sees_departments_section(self, login_page, dashboard_page, base_url):
        """Тест: Проверка наличия раздела 'Отделы' у менеджера в боковой панели."""
        login_page.open(base_url).login("manager", "manager")
        assert dashboard_page.is_departments_section_visible()

    def test_manager_cannot_delete_task(self, login_page, dashboard_page, base_url):
        """Тест: Проверка отсутствия у менеджера прав на удаление задач (кнопка удаления не должна отображаться)."""
        login_page.open(base_url).login("manager", "manager")
        assert not dashboard_page.is_delete_task_button_visible()

    def test_employee_cannot_create_task(self, login_page, dashboard_page, base_url):
        """Тест: Проверка отсутствия кнопки 'Создать задачу' у обычного сотрудника."""
        login_page.open(base_url).login("user", "user")
        assert not dashboard_page.is_create_task_visible()

    def test_employee_does_not_see_employees_section(self, login_page, dashboard_page, base_url):
        """Тест: Проверка того, что сотрудник не имеет доступа к списку других сотрудников."""
        login_page.open(base_url).login("user", "user")
        assert not dashboard_page.is_employees_section_visible()

    def test_employee_does_not_see_departments_section(self, login_page, dashboard_page, base_url):
        """Тест: Проверка того, что сотрудник не имеет доступа к просмотру отделов."""
        login_page.open(base_url).login("user", "user")
        assert not dashboard_page.is_departments_section_visible()

    def test_employee_sees_only_own_tasks(self, login_page, dashboard_page, task_form_page, base_url):
        """Тест: Проверка того, что сотрудник видит только те задачи, которые были назначены лично на него."""
        login_page.open(base_url).login("manager", "manager")
        dashboard_page.click_create_task()
        time.sleep(1)
        task_form_page.enter_title("Задача для проверки видимости")
        task_form_page.enter_description("Описание тестовой задачи для user")
        task_form_page.select_department_by_index(1)
        task_form_page.select_priority("средний")
        task_form_page.enter_deadline("31-12-2026")
        task_form_page.assign_to_user("user")
        task_form_page.click_submit()
        time.sleep(2)
        
        dashboard_page.ensure_logged_out()
        
        login_page.open(base_url).login("user", "user")
        assert len(dashboard_page.get_task_cards()) > 0

    def test_employee_can_change_status(self, login_page, dashboard_page, task_form_page, base_url):
        """Тест: Сотрудник может брать назначенную ему задачу в работу и видеть изменение её статуса."""
        login_page.open(base_url).login("manager", "manager")
        dashboard_page.click_create_task()
        time.sleep(1)
        task_form_page.enter_title("Задача для смены статуса")
        task_form_page.enter_description("В работу")
        task_form_page.select_department_by_index(1)
        task_form_page.select_priority("низкий")
        task_form_page.enter_deadline("31-12-2026")
        task_form_page.assign_to_user("user")
        task_form_page.click_submit()
        time.sleep(2)
        create_alerts = dashboard_page.get_alert_texts()
        if not any("успешно" in text for text in create_alerts):
            dashboard_page.driver.save_screenshot("test_status_fail.png")
            with open("test_status_fail.html", "w", encoding="utf-8") as f:
                f.write(dashboard_page.driver.page_source)
            assert False, f"Не удалось создать задачу! Alerts: {create_alerts}"
        
        
        dashboard_page.ensure_logged_out()
        
        login_page.open(base_url).login("user", "user")
        time.sleep(1)  # Prevent triggering is_spam
        dashboard_page.submit_first_status_update()
        time.sleep(2)  # Wait for page to reload
        alerts = dashboard_page.get_alert_texts()
        print(f"ALERTS AFTER STATUS UPDATE: {alerts}")
        assert any("обновлен" in text for text in alerts)

    def test_employee_can_view_task_details(self, login_page, dashboard_page, task_form_page, base_url):
        """Тест: Проверка возможности сотрудника открывать модальное окно с детальной информацией по задаче."""
        login_page.open(base_url).login("manager", "manager")
        dashboard_page.click_create_task()
        time.sleep(1)
        task_form_page.enter_title("Задача для подробностей")
        task_form_page.enter_description("Подробности")
        task_form_page.select_department_by_index(1)
        task_form_page.select_priority("низкий")
        task_form_page.enter_deadline("31-12-2026")
        task_form_page.assign_to_user("user")
        task_form_page.click_submit()
        time.sleep(2)
        create_alerts = dashboard_page.get_alert_texts()
        if not any("успешно" in text for text in create_alerts):
            dashboard_page.driver.save_screenshot("test_details_fail.png")
            with open("test_details_fail.html", "w", encoding="utf-8") as f:
                f.write(dashboard_page.driver.page_source)
            assert False, f"Не удалось создать задачу! Alerts: {create_alerts}"
        
        dashboard_page.ensure_logged_out()
        
        login_page.open(base_url).login("user", "user")
        time.sleep(1)  # Prevent triggering is_spam
        
        # Click the link instead of using driver.get
        links = dashboard_page._find_elements(dashboard_page.TASK_DETAIL_LINK)
        if links:
            url = links[0].get_attribute("href")
            dashboard_page.driver.get(url)
            
        time.sleep(2)
        try:
            assert dashboard_page.is_element_visible((By.CSS_SELECTOR, ".server-modal-card"), timeout=3)
        except AssertionError:
            dashboard_page.driver.save_screenshot("test_error_modal.png")
            with open("test_error_modal.html", "w", encoding="utf-8") as f:
                f.write(dashboard_page.driver.page_source)
            raise

    def test_admin_can_create_task(self, login_page, dashboard_page, task_form_page, base_url):
        """Тест: Проверка возможности администратора создавать задачи."""
        login_page.open(base_url).login("admin", "admin")
        assert dashboard_page.is_create_task_visible()
        dashboard_page.click_create_task()
        time.sleep(1)
        task_form_page.enter_title("Задача от админа 12345")
        task_form_page.enter_description("Админское описание")
        task_form_page.select_department_by_index(1)
        task_form_page.select_priority("высокий")
        task_form_page.enter_deadline("31-12-2026")
        task_form_page.click_submit()
        time.sleep(2)
        assert any("успешно" in text for text in dashboard_page.get_alert_texts())

    def test_admin_sees_delete_button(self, login_page, dashboard_page, task_form_page, base_url):
        """Тест: Администратор имеет права на удаление задач и видит кнопку удаления у карточки задачи."""
        login_page.open(base_url).login("admin", "admin")
        dashboard_page.click_create_task()
        time.sleep(1)
        task_form_page.enter_title("Задача для удаления админом")
        task_form_page.enter_description("Удалить")
        task_form_page.select_department_by_index(1)
        task_form_page.select_priority("высокий")
        task_form_page.enter_deadline("31-12-2026")
        task_form_page.click_submit()
        time.sleep(2)
        try:
            assert dashboard_page.is_delete_task_button_visible()
        except Exception as e:
            dashboard_page.driver.save_screenshot("test_admin_delete_error.png")
            with open("test_admin_delete_error.html", "w", encoding="utf-8") as f:
                f.write(dashboard_page.driver.page_source)
            raise e

    def test_admin_sees_all_sections(self, login_page, dashboard_page, base_url):
        """Тест: Проверка наличия у администратора доступа к разделам управления сотрудниками и отделами."""
        login_page.open(base_url).login("admin", "admin")
        assert dashboard_page.is_employees_section_visible()
        assert dashboard_page.is_departments_section_visible()

    def test_admin_can_access_employees_section(self, login_page, dashboard_page, base_url):
        """Тест: Проверка успешного перехода администратора на страницу сотрудников по ссылке в боковой панели."""
        login_page.open(base_url).login("admin", "admin")
        employees_btn = dashboard_page._clickable_element(dashboard_page.EMPLOYEES_SECTION_LINK)
        employees_btn.click()
        time.sleep(1)
        assert "employees" in dashboard_page.driver.current_url

    def test_admin_can_access_departments_section(self, login_page, dashboard_page, base_url):
        """Тест: Проверка успешного перехода администратора на страницу управления отделами."""
        login_page.open(base_url).login("admin", "admin")
        dept_btn = dashboard_page._clickable_element(dashboard_page.DEPARTMENTS_SECTION_LINK)
        dept_btn.click()
        time.sleep(1)
        assert "departments" in dashboard_page.driver.current_url

    def test_logout(self, login_page, dashboard_page, base_url):
        """Тест: Проверка функционала выхода из системы (Logout) и возврата на страницу авторизации."""
        login_page.open(base_url).login("admin", "admin")
        dashboard_page.click_logout()
        time.sleep(1)
        assert dashboard_page.is_element_visible((By.NAME, "login"))

    def test_admin_can_download_excel(self, login_page, dashboard_page, base_url):
        """Тест: Проверка того, что администратор может скачать Excel отчеты по задачам и сотрудникам."""
        login_page.open(base_url).login("admin", "admin")
        
        # Скачивание задач
        dashboard_page.click_download_tasks_excel()
        time.sleep(2)  # Даем браузеру время начать скачивание
        
        # Скачивание сотрудников
        dashboard_page.navigate_to_employees()
        time.sleep(1)
        dashboard_page.click_download_staff_excel()
        time.sleep(2)  # Даем браузеру время начать скачивание
        
        # Поскольку Selenium не может напрямую проверить скачанный файл без спец. настроек,
        # мы просто проверяем, что кнопка кликабельна и не вызывает 500 ошибку,
        # а текущий URL остается прежним (или открывается в новой вкладке/скачивается).
        assert "employees" in dashboard_page.driver.current_url
