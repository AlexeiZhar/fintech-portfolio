import requests
import random
import string

def test_register_new_company(auth_url):
    """Тест регистрации новой компании и входа."""
    random_num = ''.join(random.choices(string.digits, k=5))
    inn = f"11111{random_num}"[:12]  # 12 цифр, уникальный
    data = {
        "inn": inn,
        "company_name": "NewCo",
        "email": f"new_{random_num}@example.com",
        "password": "pass"
    }
    session = requests.Session()
    resp = session.post(f"{auth_url}/register", data=data, allow_redirects=False)
    if resp.status_code != 302:
        print(f"Register response status: {resp.status_code}")
        print(f"Register response text: {resp.text[:500]}")
    assert resp.status_code == 302
    assert resp.headers['Location'] == '/login'

    # Пробуем залогиниться
    login_resp = session.post(f"{auth_url}/login", data={"email": data["email"], "password": data["password"]}, allow_redirects=False)
    if login_resp.status_code != 302:
        print(f"Login response status: {login_resp.status_code}")
        print(f"Login response headers: {login_resp.headers}")
        print(f"Login response text (first 500 chars): {login_resp.text[:500]}")
    assert login_resp.status_code == 302
    assert login_resp.headers['Location'] == '/profile'

    # Проверяем профиль
    profile_resp = session.get(f"{auth_url}/profile")
    assert profile_resp.status_code == 200
    assert data["company_name"].encode() in profile_resp.content

def test_register_duplicate_inn(auth_url):
    """Тест на попытку регистрации с уже существующим ИНН."""
    import random
    import string
    random_num = ''.join(random.choices(string.digits, k=5))
    inn = f"22222{random_num}"[:12]  # уникальный ИНН

    data = {
        "inn": inn,
        "company_name": "Company A",
        "email": f"a_{random_num}@example.com",
        "password": "pass"
    }
    session = requests.Session()
    # Первая регистрация
    resp1 = session.post(f"{auth_url}/register", data=data, allow_redirects=False)
    assert resp1.status_code == 302
    assert resp1.headers['Location'] == '/login'

    # Вторая с тем же ИНН, но другим email
    data2 = {
        "inn": inn,
        "company_name": "Company B",
        "email": f"b_{random_num}@example.com",
        "password": "pass"
    }
    resp2 = session.post(f"{auth_url}/register", data=data2)
    assert resp2.status_code == 400
    assert "уже зарегистрирована" in resp2.text.lower()

def test_login_wrong_password(auth_url, registered_company):
    """Тест входа с неверным паролем."""
    session = requests.Session()
    login_data = {"email": registered_company["email"], "password": "wrongpass"}
    resp = session.post(f"{auth_url}/login", data=login_data)
    assert resp.status_code == 401
    assert "неверный email или пароль" in resp.text.lower()

def test_register_duplicate_email(auth_url):
    """Проверка, что нельзя зарегистрироваться с уже существующим email."""
    import random
    import string
    random_num = ''.join(random.choices(string.digits, k=5))
    inn1 = f"33333{random_num}"[:12]
    inn2 = f"44444{random_num}"[:12]
    email = f"duplicate_{random_num}@example.com"

    session = requests.Session()
    # Первая регистрация
    data1 = {
        "inn": inn1,
        "company_name": "Company X",
        "email": email,
        "password": "pass"
    }
    resp1 = session.post(f"{auth_url}/register", data=data1, allow_redirects=False)
    assert resp1.status_code == 302
    assert resp1.headers['Location'] == '/login'

    # Вторая регистрация с тем же email
    data2 = {
        "inn": inn2,
        "company_name": "Company Y",
        "email": email,
        "password": "pass"
    }
    resp2 = session.post(f"{auth_url}/register", data=data2)
    assert resp2.status_code == 400
    assert "email уже зарегистрирована" in resp2.text.lower()