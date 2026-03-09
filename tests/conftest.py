import pytest
import requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# Базовые URL сервисов
BASE_URL_AUTH = "http://localhost:5000"
BASE_URL_PRODUCT = "http://localhost:5001"
BASE_URL_APPLICATION = "http://localhost:5002"

@pytest.fixture
def auth_url():
    return BASE_URL_AUTH

@pytest.fixture
def product_url():
    return BASE_URL_PRODUCT

@pytest.fixture
def application_url():
    return BASE_URL_APPLICATION

@pytest.fixture(scope="session")
def driver():
    """Фикстура для Selenium WebDriver (Chrome)."""
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service)
    driver.implicitly_wait(5)
    yield driver
    driver.quit()

@pytest.fixture
def registered_company(auth_url):
    """Регистрирует тестовую компанию и возвращает её данные."""
    import random
    import string

    random_num = ''.join(random.choices(string.digits, k=5))
    inn = f"12345{random_num}"[:12]
    email = f"test_{random_num}@example.com"
    company_name = f"Test Company {random_num}"
    password = "testpass123"

    session = requests.Session()
    data = {
        "inn": inn,
        "company_name": company_name,
        "email": email,
        "password": password
    }
    resp = session.post(f"{auth_url}/register", data=data, allow_redirects=False)
    assert resp.status_code == 302
    assert resp.headers['Location'] == '/login'
    return {"inn": inn, "company_name": company_name, "email": email, "password": password, "session": session}