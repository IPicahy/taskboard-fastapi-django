def test_download_staff_excel(client, admin_headers):
    """Тест: Скачивание Excel отчета по сотрудникам."""
    response = client.get("/api/v1/reports/staff_excel", headers=admin_headers)
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    assert "attachment" in response.headers["content-disposition"]
    assert "staff_report" in response.headers["content-disposition"]

def test_download_tasks_excel(client, admin_headers):
    """Тест: Скачивание Excel отчета по задачам."""
    response = client.get("/api/v1/reports/tasks_excel", headers=admin_headers)
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    assert "attachment" in response.headers["content-disposition"]
    assert "tasks_report" in response.headers["content-disposition"]

def test_download_staff_excel_as_user(client, user_headers):
    """Тест: Юзер не может скачать отчет по сотрудникам."""
    response = client.get("/api/v1/reports/staff_excel", headers=user_headers)
    assert response.status_code == 403

def test_download_tasks_excel_as_user(client, user_headers):
    """Тест: Юзер не может скачать отчет по задачам."""
    response = client.get("/api/v1/reports/tasks_excel", headers=user_headers)
    assert response.status_code == 403
