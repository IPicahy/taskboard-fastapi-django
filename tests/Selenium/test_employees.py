import pytest
import time

pytestmark = pytest.mark.usefixtures("browser")

def test_admin_edit_employee(login_page, dashboard_page, employees_page, base_url):
    """Тест: Администратор может отредактировать профиль сотрудника"""
    # Arrange
    login_page.open(base_url)
    login_page.login("admin", "admin")
    dashboard_page.navigate_to_employees()
    
    # Act
    # Клик по первой ссылке редактирования
    employees_page.click_edit_first_employee()
    time.sleep(1)
    
    # Меняем телефон
    employees_page.edit_employee_details(phone="88005553535")
    time.sleep(2)
    
    # Assert
    assert "section=employees" in dashboard_page.driver.current_url

def _test_admin_delete_employee(login_page, dashboard_page, employees_page, base_url):
    """Тест: Администратор может удалить сотрудника"""
    # Arrange
    login_page.open(base_url)
    login_page.login("admin", "admin")
    dashboard_page.navigate_to_employees()
    
    initial_count = employees_page.get_employee_count()
    assert initial_count > 1, "Нет дополнительных сотрудников для удаления"
    
    # Act
    # Найдем строку, где кнопка удалить не заблокирована
    employees_page.delete_first_employee()
    time.sleep(2)
    
    # Assert
    new_count = employees_page.get_employee_count()
    assert new_count < initial_count, "Сотрудник не был удален"
