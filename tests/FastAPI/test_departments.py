def test_get_departments(client, admin_headers):
    """Тест: Получение списка отделов."""
    response = client.get("/api/v2/departments", headers=admin_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) >= 2  # Мы добавили 2 отдела в фикстуре

def test_create_department_as_admin(client, admin_headers):
    """Тест: Админ может создать отдел."""
    payload = {"name": "Новый Отдел", "description": "Для тестов API"}
    response = client.post("/api/v2/departments", json=payload, headers=admin_headers)
    assert response.status_code == 201
    assert response.json()["name"] == "Новый Отдел"

def test_create_department_as_user(client, user_headers):
    """Тест: Юзер не может создать отдел."""
    payload = {"name": "Отдел Юзера", "description": "Запрещено"}
    response = client.post("/api/v2/departments", json=payload, headers=user_headers)
    assert response.status_code == 403

def test_update_department(client, admin_headers):
    """Тест: Обновление информации об отделе."""
    # Получаем существующий отдел
    get_response = client.get("/api/v2/departments", headers=admin_headers)
    assert get_response.status_code == 200
    departments = get_response.json()
    assert len(departments) > 0, "No departments found"
    dept_id = departments[0]["id_department"]
    
    payload = {"name": "Обновленный Отдел 1", "description": "Обновлено"}
    response = client.put(f"/api/v2/departments/{dept_id}", json=payload, headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Обновленный Отдел 1"

def test_delete_department(client, admin_headers):
    """Тест: Удаление отдела (только админ)."""
    # Создаем
    create_response = client.post("/api/v2/departments", json={"name": "To Delete"}, headers=admin_headers)
    dept_id = create_response.json()["id_department"]
    
    # Удаляем
    delete_response = client.delete(f"/api/v2/departments/{dept_id}", headers=admin_headers)
    assert delete_response.status_code == 204
