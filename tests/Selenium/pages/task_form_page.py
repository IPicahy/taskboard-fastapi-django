from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from .base_page import BasePage

class TaskFormPage(BasePage):
    TITLE_INPUT = (By.NAME, "title")
    DESC_INPUT = (By.NAME, "description")
    DEPT_SELECT = (By.NAME, "department_id")
    PRIORITY_SELECT = (By.NAME, "priority")
    DEADLINE_INPUT = (By.NAME, "deadline")
    SUBMIT_BUTTON = (By.XPATH, "//button[contains(text(), 'Создать')]")
    
    def disable_html5_validation(self):
        """Отключает HTML5 валидацию для тестирования серверных ошибок"""
        self.driver.execute_script("document.querySelectorAll('form').forEach(f => f.noValidate = true);")
        return self
        
    def enter_title(self, title: str):
        self.fill_field(self.TITLE_INPUT, title)
        return self
        
    def enter_description(self, description: str):
        self.fill_field(self.DESC_INPUT, description)
        return self
        
    def select_department_by_index(self, index: int):
        try:
            element = self._find_element(self.DEPT_SELECT)
            Select(element).select_by_index(index)
        except Exception:
            pass # Если нет отделов
        return self
        
    def select_priority(self, value: str):
        element = self._find_element(self.PRIORITY_SELECT)
        Select(element).select_by_value(value)
        return self
        
    def enter_deadline(self, deadline: str):
        self.fill_field(self.DEADLINE_INPUT, deadline)
        return self
        
    def assign_to_user(self, login: str):
        checkbox_locator = (By.XPATH, f"//input[@name='assigned_to_logins' and @value='{login}']")
        checkbox = self._find_element(checkbox_locator)
        if not checkbox.is_selected():
            checkbox.click()
        return self
        
    def click_submit(self):
        btn = self._clickable_element(self.SUBMIT_BUTTON)
        btn.click()
        return self
