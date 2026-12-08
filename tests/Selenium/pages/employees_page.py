from selenium.webdriver.common.by import By
from .base_page import BasePage

class EmployeesPage(BasePage):
    # Locators
    SEARCH_INPUT = (By.NAME, "emp_search")
    SEARCH_BUTTON = (By.CSS_SELECTOR, "form[action*='index'] button.btn-primary")
    EMPLOYEE_CARDS = (By.CSS_SELECTOR, "table.admin-table tbody tr")
    EDIT_EMPLOYEE_LINKS = (By.CSS_SELECTOR, "a[href*='edit_employee=']")
    DELETE_EMPLOYEE_FORMS = (By.CSS_SELECTOR, "form[action*='/employees/delete/']")
    DELETE_EMPLOYEE_BUTTONS = (By.CSS_SELECTOR, "form[action*='/employees/delete/'] button.danger")
    
    # Edit form locators
    EDIT_FORM = (By.CSS_SELECTOR, "form[action*='/employees/edit/']")
    FIRST_NAME_INPUT = (By.NAME, "first_name")
    LAST_NAME_INPUT = (By.NAME, "last_name")
    PHONE_INPUT = (By.NAME, "phone")
    ROLE_SELECT = (By.NAME, "role")
    SUBMIT_EDIT_BUTTON = (By.CSS_SELECTOR, "form[action*='/employees/edit/'] button[type='submit'].btn-primary")

    def search_employee(self, text: str):
        self.enter_text(self.SEARCH_INPUT, text)
        self.click(self.SEARCH_BUTTON)

    def get_employee_count(self) -> int:
        try:
            return len(self._find_elements(self.EMPLOYEE_CARDS, timeout=2))
        except TimeoutException:
            return 0

    def click_edit_first_employee(self):
        self.click(self.EDIT_EMPLOYEE_LINKS)

    def edit_employee_details(self, first_name=None, last_name=None, phone=None, role=None):
        if first_name is not None:
            self.enter_text(self.FIRST_NAME_INPUT, first_name)
        if last_name is not None:
            self.enter_text(self.LAST_NAME_INPUT, last_name)
        if phone is not None:
            self.enter_text(self.PHONE_INPUT, phone)
        if role is not None:
            self._select_dropdown(self.ROLE_SELECT, role)
            
        self.click(self.SUBMIT_EDIT_BUTTON)

    def _select_dropdown(self, locator, value):
        from selenium.webdriver.support.ui import Select
        element = self._find_element(locator)
        select = Select(element)
        select.select_by_value(value)

    def delete_first_employee(self):
        btn = self._find_element(self.DELETE_EMPLOYEE_BUTTONS)
        self.driver.execute_script("arguments[0].click();", btn)
        self.accept_alert()
