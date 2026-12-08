from selenium.webdriver.common.by import By
from .base_page import BasePage

class TaskDetailPage(BasePage):
    # Locators
    MODAL_OVERLAY = (By.CSS_SELECTOR, ".server-modal-overlay")
    MODAL_CARD = (By.CSS_SELECTOR, ".server-modal-card")
    CLOSE_BUTTON = (By.CSS_SELECTOR, ".modal-close-outside")

    # Comments
    COMMENT_INPUT = (By.CSS_SELECTOR, "form[action*='/tasks/add_comment/'] textarea")
    SUBMIT_COMMENT_BUTTON = (By.CSS_SELECTOR, "form[action*='/tasks/add_comment/'] button[type='submit']")
    COMMENT_CARDS = (By.CSS_SELECTOR, ".comment-card")
    PIN_COMMENT_FORMS = (By.CSS_SELECTOR, "form[action*='/tasks/toggle_pin_comment/']")
    PIN_COMMENT_BUTTONS = (By.CSS_SELECTOR, "form[action*='/tasks/toggle_pin_comment/'] button")

    # Files
    FILE_INPUT = (By.CSS_SELECTOR, "form[action*='/tasks/upload_file/'] input[type='file']")
    SUBMIT_FILE_BUTTON = (By.CSS_SELECTOR, "form[action*='/tasks/upload_file/'] button[type='submit']")
    FILE_LINKS = (By.CSS_SELECTOR, "a[href*='/tasks/download_file/']")

    # Pinning Task
    PIN_TASK_FORM = (By.CSS_SELECTOR, "form[action*='/tasks/toggle_pin/']:not(form:has(input[name='target_user_login']))")
    PIN_TASK_BUTTON = (By.CSS_SELECTOR, "form[action*='/tasks/toggle_pin/']:not(form:has(input[name='target_user_login'])) button")

    # Assign Users (for Manager/Admin)
    ASSIGN_SELECT = (By.CSS_SELECTOR, "form[action*='/tasks/assign_user/'] select")
    ASSIGN_BUTTON = (By.CSS_SELECTOR, "form[action*='/tasks/assign_user/'] button[type='submit']")
    UNASSIGN_BUTTONS = (By.CSS_SELECTOR, "form[action*='/tasks/unassign_user/'] button")

    def is_modal_open(self) -> bool:
        return self.is_element_visible(self.MODAL_CARD)

    def close_modal(self):
        self.click(self.CLOSE_BUTTON)

    def add_comment(self, text: str):
        self.enter_text(self.COMMENT_INPUT, text)
        self.click(self.SUBMIT_COMMENT_BUTTON)

    def get_comments_count(self) -> int:
        return len(self._find_elements(self.COMMENT_CARDS, timeout=2))

    def pin_first_comment(self):
        self.click(self.PIN_COMMENT_BUTTONS)

    def upload_file(self, file_path: str):
        element = self._find_element(self.FILE_INPUT)
        element.send_keys(file_path)
        self.click(self.SUBMIT_FILE_BUTTON)

    def get_files_count(self) -> int:
        return len(self._find_elements(self.FILE_LINKS, timeout=2))

    def toggle_pin_task(self):
        self.click(self.PIN_TASK_BUTTON)

    def assign_first_available_user(self):
        from selenium.webdriver.support.ui import Select
        element = self._find_element(self.ASSIGN_SELECT)
        select = Select(element)
        
        # Находим первую опцию, у которой value не пустое
        for option in select.options:
            val = option.get_attribute("value")
            if val and val.strip():
                select.select_by_value(val)
                break
        
        self.click(self.ASSIGN_BUTTON)

    def unassign_first_user(self):
        self.click(self.UNASSIGN_BUTTONS)
