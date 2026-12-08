from selenium.webdriver.common.by import By
from .base_page import BasePage

class DepartmentsPage(BasePage):
    # Locators
    CREATE_FORM = (By.CSS_SELECTOR, "form[action*='/departments/create/']")
    CREATE_NAME_INPUT = (By.CSS_SELECTOR, "form[action*='/departments/create/'] input[name='name']")
    CREATE_DESC_INPUT = (By.CSS_SELECTOR, "form[action*='/departments/create/'] textarea[name='description']")
    SUBMIT_CREATE_BUTTON = (By.CSS_SELECTOR, "form[action*='/departments/create/'] button[type='submit']")

    DEPARTMENT_CARDS = (By.CSS_SELECTOR, "div.board-grid > div > div.department-card, .department-card") # Usually these are rendered in a grid
    EDIT_DEPT_LINKS = (By.CSS_SELECTOR, "a[href*='edit_department=']")
    EDIT_DEPT_LINKS = (By.CSS_SELECTOR, "a[href*='edit_department=']")
    DELETE_DEPT_FORMS = (By.CSS_SELECTOR, "form[action*='/departments/delete/']")
    DELETE_DEPT_BUTTONS = (By.CSS_SELECTOR, "form[action*='/departments/delete/'] button.danger")

    EDIT_FORM = (By.CSS_SELECTOR, "form[action*='/departments/edit/']")
    EDIT_NAME_INPUT = (By.CSS_SELECTOR, "form[action*='/departments/edit/'] input[name='name']")
    EDIT_DESC_INPUT = (By.CSS_SELECTOR, "form[action*='/departments/edit/'] input[name='description']")
    SUBMIT_EDIT_BUTTON = (By.CSS_SELECTOR, "form[action*='/departments/edit/'] button[type='submit']")

    OPEN_CREATE_MODAL_LINK = (By.CSS_SELECTOR, "a[href*='create_department=1']")

    def open_create_modal(self):
        self.click(self.OPEN_CREATE_MODAL_LINK)

    def create_department(self, name: str, description: str):
        self.enter_text(self.CREATE_NAME_INPUT, name)
        self.enter_text(self.CREATE_DESC_INPUT, description)
        self.click(self.SUBMIT_CREATE_BUTTON)

    def get_department_count(self) -> int:
        try:
            return len(self._find_elements(self.DELETE_DEPT_BUTTONS, timeout=2))
        except TimeoutException:
            return 0

    def click_edit_first_department(self):
        self.click(self.EDIT_DEPT_LINKS)

    def edit_department_details(self, name=None, description=None):
        if name is not None:
            self.enter_text(self.EDIT_NAME_INPUT, name)
        if description is not None:
            self.enter_text(self.EDIT_DESC_INPUT, description)
        self.click(self.SUBMIT_EDIT_BUTTON)

    def delete_first_department(self):
        btn = self._find_element(self.DELETE_DEPT_BUTTONS)
        self.driver.execute_script("arguments[0].click();", btn)
        self.accept_alert()
