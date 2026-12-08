def get_first_department_id(client, headers):
    response = client.get("/api/v2/departments", headers=headers)
    assert response.status_code == 200
    departments = response.json()
    assert len(departments) > 0, "No departments found in the DB"
    return departments[0]["id_department"]

def test_create_task(client, admin_headers):
    """Тест: Создание задачи."""
    dept_id = get_first_department_id(client, admin_headers)
    payload = {
        "title": "Новая задача API",
        "description": "Описание задачи API",
        "department_id": dept_id,
        "status": "новая",
        "priority": "высокая",
        "deadline": "2026-12-31"
    }
    response = client.post("/api/v2/tasks", json=payload, headers=admin_headers)
    assert response.status_code == 201
    assert response.json()["title"] == "Новая задача API"

def test_get_tasks(client, admin_headers):
    """Тест: Получение списка задач."""
    response = client.get("/api/v2/tasks", headers=admin_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_assign_task(client, admin_headers):
    """Тест: Назначение задачи пользователю."""
    dept_id = get_first_department_id(client, admin_headers)
    # Создаем задачу
    payload = {
        "title": "Задача для назначения",
        "description": "Описание",
        "department_id": dept_id,
        "status": "новая",
        "priority": "средняя",
        "deadline": "2026-12-31"
    }
    create_response = client.post("/api/v2/tasks", json=payload, headers=admin_headers)
    assert create_response.status_code == 201
    task_id = create_response.json()["id_task"]
    
    # Назначаем
    assign_payload = {"id_task": task_id, "assigned_to": "user"}
    assign_response = client.post("/api/v2/tasks/assign", json=assign_payload, headers=admin_headers)
    assert assign_response.status_code == 200

def test_complete_task(client, admin_headers):
    """Тест: Завершение задачи."""
    dept_id = get_first_department_id(client, admin_headers)
    # Создаем задачу
    payload = {
        "title": "Задача для завершения",
        "description": "Описание",
        "department_id": dept_id,
        "status": "новая",
        "priority": "средняя",
        "deadline": "2026-12-31",
        "assigned_to_logins": ["admin"]
    }
    create_response = client.post("/api/v2/tasks", json=payload, headers=admin_headers)
    task_id = create_response.json()["id_task"]
    
    # Пытаемся завершить
    complete_response = client.post(f"/api/v2/tasks/{task_id}/complete", headers=admin_headers)
    if complete_response.status_code != 200:
        print("ERROR:", complete_response.text)
    assert complete_response.status_code == 200
    assert complete_response.json()["status"] == "завершена"
