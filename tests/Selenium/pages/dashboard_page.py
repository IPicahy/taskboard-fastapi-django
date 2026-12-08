from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from .base_page import BasePage
import time

class DashboardPage(BasePage):
    CREATE_TASK_LINK = (By.XPATH, "//a[contains(@href, 'create_task=1')]")
    EMPLOYEES_SECTION_LINK = (By.CSS_SELECTOR, ".sidebar-sections a[href*='section=employees']")
    DEPARTMENTS_SECTION_LINK = (By.CSS_SELECTOR, ".sidebar-sections a[href*='section=departments']")
    EXCEL_TASKS_LINK = (By.CSS_SELECTOR, "a[href*='tasks_excel']")
    EXCEL_STAFF_LINK = (By.CSS_SELECTOR, "a[href*='staff_excel']")
    LOGOUT_FORM = (By.CSS_SELECTOR, "form[action*='logout']")
    LOGOUT_BUTTON = (By.CSS_SELECTOR, "form[action*='logout'] button")
    TASK_CARD = (By.CSS_SELECTOR, ".task-card")
    TASK_DELETE_BUTTON = (By.CSS_SELECTOR, "form[action*='/tasks/delete/'] button.danger")
    TASK_DETAIL_LINK = (By.CSS_SELECTOR, "a[href*='task_detail=']")
    STATUS_UPDATE_FORM = (By.CSS_SELECTOR, "form[action*='update_status']")
    
    def is_create_task_visible(self) -> bool:
        try:
            return len(self._find_elements(self.CREATE_TASK_LINK, timeout=2)) > 0
        except TimeoutException:
            return False
            
    def is_employees_section_visible(self) -> bool:
        try:
            return len(self._find_elements(self.EMPLOYEES_SECTION_LINK, timeout=2)) > 0
        except TimeoutException:
            return False
            
    def is_departments_section_visible(self) -> bool:
        try:
            return len(self._find_elements(self.DEPARTMENTS_SECTION_LINK, timeout=2)) > 0
        except TimeoutException:
            return False
            
    def get_task_cards(self):
        try:
            return self._find_elements(self.TASK_CARD, timeout=3)
        except TimeoutException:
            return []
            
    def click_download_tasks_excel(self):
        self._clickable_element(self.EXCEL_TASKS_LINK).click()
        return self
        
    def click_download_staff_excel(self):
        self._clickable_element(self.EXCEL_STAFF_LINK).click()
        return self
            
    def is_delete_task_button_visible(self) -> bool:
        try:
            return len(self._find_elements(self.TASK_DELETE_BUTTON, timeout=2)) > 0
        except TimeoutException:
            return False
            
    def click_create_task(self):
        btn = self._clickable_element(self.CREATE_TASK_LINK)
        btn.click()
        return self
        
    def click_logout(self):
        try:
            form = self._find_element(self.LOGOUT_FORM, timeout=2)
            form.submit()
        except TimeoutException:
            pass
        return self
        
    def navigate_to_employees(self):
        self.click(self.EMPLOYEES_SECTION_LINK)
        return self
        
    def navigate_to_departments(self):
        self.click(self.DEPARTMENTS_SECTION_LINK)
        return self
        
    def click_delete_first_task(self):
        btn = self._find_element(self.TASK_DELETE_BUTTON)
        self.driver.execute_script("arguments[0].click();", btn)
        return self
        
    def click_first_task_detail(self):
        links = self._find_elements(self.TASK_DETAIL_LINK)
        if links:
            url = links[0].get_attribute("href")
            self.driver.get(url)
        return self
        
    def click_first_status_update(self):
        forms = self._find_elements(self.STATUS_UPDATE_FORM)
        assert forms, "No status update forms found on the page!"
        btn = forms[0].find_element(By.CSS_SELECTOR, "button")
        btn.click()
        return self

    def submit_first_status_update(self):
        forms = self._find_elements(self.STATUS_UPDATE_FORM)
        assert forms, "No status update forms found on the page!"
        btn = forms[0].find_element(By.CSS_SELECTOR, "button")
        self.driver.execute_script("arguments[0].scrollIntoView(true);", btn)
        time.sleep(0.5)
        btn.click()
        return self
        
    def ensure_logged_out(self):
        """Проверяет, авторизован ли пользователь. Если да - делает logout."""
        try:
            # Ищем форму логаута с таймаутом 1 сек
            if self.is_element_visible(self.LOGOUT_FORM, timeout=1):
                self.click_logout()
                time.sleep(1)
        except Exception:
            pass
            
    def is_element_visible(self, locator: tuple, timeout: int = 5) -> bool:
        """Вспомогательный метод"""
        try:
            self._find_element(locator, timeout)
            return True
        except TimeoutException:
            return False
