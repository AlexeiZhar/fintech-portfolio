import time

def test_user_journey(driver, auth_url):
    """Полный пользовательский сценарий: регистрация, вход, просмотр продукта, заявка."""
    import random
    import string
    random_num = ''.join(random.choices(string.digits, k=5))
    inn = f"12345{random_num}"[:12]
    company_name = f"Selenium Test Co {random_num}"
    email = f"selenium_{random_num}@test.ru"
    password = "testpass123"

    driver.get(auth_url)

    # Переходим на регистрацию
    driver.find_element("link text", "Регистрация").click()
    time.sleep(1)

    driver.find_element("name", "inn").send_keys(inn)
    driver.find_element("name", "company_name").send_keys(company_name)
    driver.find_element("name", "email").send_keys(email)
    driver.find_element("name", "password").send_keys(password)
    driver.find_element("css selector", "button[type='submit']").click()
    time.sleep(1)

    # Должны оказаться на странице входа
    assert "Вход" in driver.page_source

    # Логинимся
    driver.find_element("name", "email").send_keys(email)
    driver.find_element("name", "password").send_keys(password)
    driver.find_element("css selector", "button[type='submit']").click()
    time.sleep(1)

    # Проверяем, что попали в личный кабинет
    assert "Личный кабинет" in driver.page_source
    assert company_name in driver.page_source

    # Переходим к продуктам
    driver.find_element("link text", "Наши продукты").click()
    time.sleep(1)

    # Выбираем продукт "Кредит"
    driver.find_element("link text", "Кредит").click()
    time.sleep(1)

    # Проверяем наличие требований
    assert "Требования" in driver.page_source

    # Заполняем заявку
    driver.find_element("id", "contact_name").send_keys("Тестовый Тест")
    driver.find_element("id", "contact_phone").send_keys("+79998887766")
    driver.find_element("css selector", "#application-form button").click()
    time.sleep(2)

    # Проверяем сообщение об успехе
    assert "Заявка отправлена" in driver.page_source