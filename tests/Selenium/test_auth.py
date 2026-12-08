from selenium.webdriver.common.by import By
import time

class TestAuth:
    """Тесты проверки авторизации и валидации пустых полей (POM)"""

    def test_login_empty_fields(self, login_page, base_url):
        """Тест: Проверка появления ошибки валидации при попытке входа с пустыми логином и паролем"""
        # Arrange
        login_page.open(base_url)
        login_page.disable_html5_validation()
        
        # Act
        login_page.enter_login("")
        login_page.enter_password("")
        login_page.click_submit()
        
        # Assert
        alert_texts = login_page.get_alert_texts()
        assert any("Поле 'Логин' не заполнено" in text for text in alert_texts), f"Фактические сообщения: {alert_texts}"

    def test_login_empty_password(self, login_page, base_url):
        """Тест: Проверка появления ошибки при попытке входа с указанным логином, но пустым паролем"""
        # Arrange
        login_page.open(base_url)
        login_page.disable_html5_validation()
        
        # Act
        login_page.enter_login("admin")
        login_page.enter_password("")
        login_page.click_submit()
        
        # Assert
        alert_texts = login_page.get_alert_texts()
        assert any("Поле 'Пароль' не заполнено" in text for text in alert_texts), f"Фактические сообщения: {alert_texts}"

    def test_login_short_password(self, login_page, base_url):
        """Тест: Проверка обработки ошибки ввода слишком короткого пароля (менее 5 символов)"""
        # Arrange
        login_page.open(base_url)
        
        # Act
        login_page.enter_login("admin")
        login_page.enter_password("123")
        login_page.click_submit()
        
        # Assert
        alert_texts = login_page.get_alert_texts()
        assert any("Пароль должен быть длиннее 5 символов" in text for text in alert_texts), f"Фактические сообщения: {alert_texts}"

    def test_login_success(self, login_page, base_url):
        """Тест: Проверка успешной авторизации администратора с корректными учетными данными"""
        # Arrange
        login_page.open(base_url)
        
        # Act
        login_page.login("admin", "admin") # Успешный вход
        
        # Assert
        alert_texts = login_page.get_alert_texts()
        assert any("Добро пожаловать" in text for text in alert_texts), f"Фактические сообщения: {alert_texts}"
