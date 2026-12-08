from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 5)
        
    def _find_element(self, locator: tuple, timeout: int = 5):
        wait = WebDriverWait(self.driver, timeout)
        return wait.until(EC.visibility_of_element_located(locator))
        
    def _find_elements(self, locator: tuple, timeout: int = 5):
        wait = WebDriverWait(self.driver, timeout)
        return wait.until(EC.presence_of_all_elements_located(locator))
        
    def _clickable_element(self, locator: tuple, timeout: int = 5):
        wait = WebDriverWait(self.driver, timeout)
        return wait.until(EC.element_to_be_clickable(locator))
        
    def get_text(self, locator: tuple) -> str:
        return self._find_element(locator).text
        
    def fill_field(self, locator: tuple, text: str):
        field = self._find_element(locator)
        field.clear()
        field.send_keys(text)
        return self
        
    def enter_text(self, locator: tuple, text: str):
        return self.fill_field(locator, text)
        
    def click(self, locator: tuple):
        element = self._clickable_element(locator)
        element.click()
        return self
        
    def is_element_visible(self, locator: tuple, timeout: int = 5) -> bool:
        try:
            self._find_element(locator, timeout)
            return True
        except TimeoutException:
            return False
            
    def accept_alert(self):
        try:
            alert = self.wait.until(EC.alert_is_present())
            alert.accept()
        except TimeoutException:
            pass
        return self
        
    def get_alert_texts(self):
        """Возвращает тексты всех toast-уведомлений"""
        try:
            alerts = self._find_elements((By.CSS_SELECTOR, ".toast-container .alert-box span"), timeout=10)
            return [a.text for a in alerts]
        except TimeoutException:
            return []
