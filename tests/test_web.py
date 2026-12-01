from typing import Any

import pytest
import uvicorn
from fastapi.testclient import TestClient

from cost_calc.web import app, run_server

client = TestClient(app)


class TestWebGui:
    def test_index_returns_html_page(self) -> None:
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
        assert "Batch Cost Calculator" in response.text
        assert "/api/calculate" in response.text

    def test_list_tiers_returns_default_tiers(self) -> None:
        response = client.get("/api/tiers")
        assert response.status_code == 200
        assert response.json() == [
            {"min_quantity": 10, "discount_percent": "5"},
            {"min_quantity": 50, "discount_percent": "10"},
            {"min_quantity": 100, "discount_percent": "15"},
        ]

    def test_calculate_tiered_with_buffer_and_tax(self) -> None:
        response = client.post(
            "/api/calculate",
            json={
                "unit_price": "19.99",
                "quantity": 12,
                "buffer_percent": "5",
                "tax_percent": "19",
                "use_tiers": True,
                "currency": "EUR",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["subtotal"] == "239.88"
        assert data["discount_percent"] == "5"
        assert data["discount_amount"] == "11.99"
        assert data["buffer_amount"] == "11.39"
        assert data["tax_amount"] == "45.46"
        assert data["total"] == "284.74"
        assert data["currency"] == "EUR"
        assert data["formatted_total"] == "284,74 €"

    def test_calculate_manual_discount_usd(self) -> None:
        response = client.post(
            "/api/calculate",
            json={
                "unit_price": "10.00",
                "quantity": 3,
                "discount_percent": "10",
                "buffer_percent": "5",
                "tax_percent": "0",
                "use_tiers": False,
                "currency": "usd",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == "28.35"
        assert data["currency"] == "USD"
        assert data["formatted_total"] == "$28.35"

    @pytest.mark.parametrize(
        "payload",
        [
            {"unit_price": "-1.00", "quantity": 5},
            {"unit_price": "10.00", "quantity": -2},
            {"unit_price": "10.00", "quantity": 5, "discount_percent": "120"},
            {"unit_price": "10.00", "quantity": 5, "tax_percent": "-5"},
            {"unit_price": "10.00", "quantity": 5, "currency": "   "},
            {"unit_price": "not-a-price", "quantity": 5},
        ],
    )
    def test_calculate_invalid_inputs_return_422(self, payload: dict[str, Any]) -> None:
        response = client.post("/api/calculate", json=payload)
        assert response.status_code == 422
        assert "detail" in response.json()

    def test_run_server_invokes_uvicorn(self, monkeypatch: pytest.MonkeyPatch) -> None:
        captured: dict[str, Any] = {}

        def fake_run(target_app: Any, *, host: str, port: int) -> None:
            captured["app"] = target_app
            captured["host"] = host
            captured["port"] = port

        monkeypatch.setattr(uvicorn, "run", fake_run)
        run_server(host="0.0.0.0", port=9000)

        assert captured == {"app": app, "host": "0.0.0.0", "port": 9000}
