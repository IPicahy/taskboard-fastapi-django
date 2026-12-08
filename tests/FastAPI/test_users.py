def test_get_users(client, admin_headers):
    """Тест: Получение списка пользователей."""
    response = client.get("/api/v2/users", headers=admin_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) >= 3  # admin, manager, user

def get_first_department_id(client, headers):
    response = client.get("/api/v2/departments", headers=headers)
    assert response.status_code == 200
    departments = response.json()
    assert len(departments) > 0, "No departments found in the DB"
    return departments[0]["id_department"]

def test_create_user_as_admin(client, admin_headers):
    """Тест: Админ может создать пользователя."""
    dept_id = get_first_department_id(client, admin_headers)
    payload = {
        "login": "new_user",
        "password": "Password123!",
        "role": "employee",
        "first_name": "Test",
        "last_name": "Test",
        "email": "test@test.com",
        "department_id": dept_id,
        "birth_date": "1990-01-01"
    }
    response = client.post("/api/v2/users", json=payload, headers=admin_headers)
    assert response.status_code == 201
    assert response.json()["login"] == "new_user"

def test_create_user_as_manager(client, manager_headers):
    """Тест: Менеджер не может создавать сотрудников."""
    payload = {
        "login": "manageruser",
        "password": "password123",
        "role": "user",
        "first_name": "Иван",
        "last_name": "Иванов",
        "department_id": 1
    }
    response = client.post("/api/v2/users", json=payload, headers=manager_headers)
    assert response.status_code == 403

def test_get_user_by_login(client, admin_headers):
    """Тест: Получение информации о пользователе."""
    response = client.get("/api/v2/users/admin", headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["login"] == "admin"
