from selenium.webdriver.common.by import By
from .base_page import BasePage

class LoginPage(BasePage):
    LOGIN_INPUT = (By.NAME, "login")
    PASSWORD_INPUT = (By.NAME, "password")
    SUBMIT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    
    def open(self, base_url: str):
        self.driver.get(base_url)
        return self
        
    def disable_html5_validation(self):
        """Отключает HTML5 валидацию для тестирования серверных проверок"""
        self.driver.execute_script("document.querySelectorAll('form').forEach(f => f.noValidate = true);")
        return self
        
    def bypass_password_manager(self):
        """Превращает поле пароля в текст, чтобы обойти менеджер паролей Chrome"""
        self.driver.execute_script("if(document.getElementsByName('password')[0]) document.getElementsByName('password')[0].type = 'text';")
        return self
        
    def enter_login(self, username: str):
        self.fill_field(self.LOGIN_INPUT, username)
        return self
        
    def enter_password(self, password: str):
        self.bypass_password_manager()
        self.fill_field(self.PASSWORD_INPUT, password)
        return self
        
    def click_submit(self):
        btn = self._clickable_element(self.SUBMIT_BUTTON)
        btn.click()
        return self
        
    def login(self, username, password):
        self.enter_login(username)
        self.enter_password(password)
        self.click_submit()
        return self
