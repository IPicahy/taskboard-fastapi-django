def test_login_success(client):
    """Тест: Успешный вход в систему."""
    response = client.post("/api/v2/auth/login", data={"username": "admin", "password": "admin"})
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"

def test_login_invalid_credentials(client):
    """Тест: Логин с неверными данными."""
    payload = {"username": "admin", "password": "wrongpassword"}
    response = client.post("/api/v2/auth/login", data=payload)
    assert response.status_code == 401
    assert "Неверные учетные данные" in response.json()["detail"]

def test_refresh_token_no_token(client):
    """Тест: Ошибка при попытке обновить токен без самого токена."""
    response = client.post("/api/v2/auth/refresh")
    assert response.status_code in [401, 422]
