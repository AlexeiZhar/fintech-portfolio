import requests

def test_create_application_direct(application_url):
    """Тест создания заявки напрямую через application_service."""
    data = {
        "company_id": 1,
        "product_slug": "credit",
        "contact_name": "Иван",
        "contact_phone": "+79991234567"
    }
    resp = requests.post(f"{application_url}/api/applications", json=data)
    assert resp.status_code == 201
    result = resp.json()
    assert "id" in result

def test_create_application_through_auth(auth_url, registered_company):
    """Тест создания заявки через auth_service (с авторизацией)."""
    session = registered_company["session"]
    # Логинимся (отключаем авто-редирект, чтобы проверить статус 302)
    login_resp = session.post(f"{auth_url}/login", data={
        "email": registered_company["email"],
        "password": registered_company["password"]
    }, allow_redirects=False)
    assert login_resp.status_code == 302
    assert login_resp.headers['Location'] == '/profile'

    # Теперь отправляем заявку (сессия уже содержит куки)
    app_data = {
        "product_slug": "credit",
        "contact_name": "Петр",
        "contact_phone": "+71112223344"
    }
    resp = session.post(f"{auth_url}/api/apply", json=app_data)
    assert resp.status_code == 201
    result = resp.json()
    assert "id" in result

def test_create_application_unauthorized(auth_url):
    """Попытка создать заявку без авторизации."""
    session = requests.Session()
    app_data = {
        "product_slug": "credit",
        "contact_name": "Петр",
        "contact_phone": "+71112223344"
    }
    resp = session.post(f"{auth_url}/api/apply", json=app_data)
    assert resp.status_code == 401

def test_create_application_empty_fields(application_url):
    """Попытка создать заявку с пустыми контактными данными (ожидается ошибка)."""
    data = {
        "company_id": 1,
        "product_slug": "credit",
        "contact_name": "",
        "contact_phone": ""
    }
    resp = requests.post(f"{application_url}/api/applications", json=data)
    # Ожидаем ошибку валидации (400)
    assert resp.status_code == 400