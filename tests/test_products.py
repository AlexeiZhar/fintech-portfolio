import requests
import pytest

def test_get_products_list(product_url):
    """Проверка получения списка продуктов."""
    resp = requests.get(f"{product_url}/api/products")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) > 0
    # Проверим наличие полей у первого продукта
    first = data[0]
    assert "id" in first
    assert "name" in first
    assert "slug" in first

@pytest.mark.parametrize("slug", ["credit", "vkl", "rko", "factoring-classic", "factoring-agent", "savings", "leasing", "overdraft"])
def test_get_product_detail(product_url, slug):
    """Проверка получения деталей каждого продукта."""
    resp = requests.get(f"{product_url}/api/products/{slug}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["slug"] == slug
    assert "requirements" in data
    assert len(data["requirements"]) > 0, f"Требования для продукта {slug} пусты"
    assert isinstance(data["requirements"], list)

def test_get_nonexistent_product(product_url):
    """Запрос несуществующего продукта должен вернуть 404."""
    resp = requests.get(f"{product_url}/api/products/nonexistent")
    assert resp.status_code == 404