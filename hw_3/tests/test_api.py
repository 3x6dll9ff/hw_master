from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_calculate_discount_standard() -> None:
    response = client.post(
        "/calculate-discount",
        json={"price": 100.0, "discount_percent": 20.0, "is_vip": False},
    )
    assert response.status_code == 200
    assert response.json() == {
        "original_price": 100.0,
        "applied_discount_percent": 20.0,
        "final_price": 80.0,
    }


def test_calculate_discount_vip_bonus() -> None:
    response = client.post(
        "/calculate-discount",
        json={"price": 200.0, "discount_percent": 10.0, "is_vip": True},
    )
    assert response.status_code == 200
    assert response.json() == {
        "original_price": 200.0,
        "applied_discount_percent": 15.0,
        "final_price": 170.0,
    }


def test_calculate_discount_zero_percent_edge_case() -> None:
    response = client.post(
        "/calculate-discount",
        json={"price": 50.0, "discount_percent": 0.0, "is_vip": False},
    )
    assert response.status_code == 200
    assert response.json()["final_price"] == 50.0


def test_calculate_discount_vip_cap_at_100_edge_case() -> None:
    response = client.post(
        "/calculate-discount",
        json={"price": 100.0, "discount_percent": 98.0, "is_vip": True},
    )
    assert response.status_code == 200
    assert response.json()["applied_discount_percent"] == 100.0
    assert response.json()["final_price"] == 0.0


def test_calculate_discount_negative_price_invalid() -> None:
    response = client.post(
        "/calculate-discount",
        json={"price": -10.0, "discount_percent": 10.0},
    )
    assert response.status_code == 422


def test_calculate_discount_zero_price_invalid() -> None:
    response = client.post(
        "/calculate-discount",
        json={"price": 0.0, "discount_percent": 10.0},
    )
    assert response.status_code == 422


def test_calculate_discount_out_of_range_invalid() -> None:
    response = client.post(
        "/calculate-discount",
        json={"price": 100.0, "discount_percent": 150.0},
    )
    assert response.status_code == 422


def test_read_item_valid() -> None:
    response = client.get("/items/42?q=laptop")
    assert response.status_code == 200
    assert response.json() == {"item_id": 42, "query": "laptop"}


def test_read_item_invalid_id() -> None:
    response = client.get("/items/0")
    assert response.status_code == 422
