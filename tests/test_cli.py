import json

import pytest

from cost_calc.cli import main


class TestCli:
    def test_text_output_with_tiered_buffer_and_tax(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        exit_code = main(
            ["--price", "19.99", "--qty", "12", "--tiered", "--buffer", "5", "--tax", "19"]
        )
        captured = capsys.readouterr()

        assert exit_code == 0
        assert captured.err == ""
        assert "Subtotal:    239.88" in captured.out
        assert "Discount:   -11.99 (5%)" in captured.out
        assert "Buffer:     +11.39 (5%)" in captured.out
        assert "Tax:        +45.46 (19%)" in captured.out
        assert "Total:       284,74 €" in captured.out

    def test_json_output_with_custom_currency(self, capsys: pytest.CaptureFixture[str]) -> None:
        exit_code = main(
            [
                "--price",
                "10.00",
                "--qty",
                "3",
                "--discount",
                "10",
                "--buffer",
                "5",
                "--currency",
                "usd",
                "--json",
            ]
        )
        captured = capsys.readouterr()

        assert exit_code == 0
        assert captured.err == ""
        data = json.loads(captured.out)
        assert data["subtotal"] == "30.00"
        assert data["discount_amount"] == "3.00"
        assert data["buffer_amount"] == "1.35"
        assert data["tax_amount"] == "0.00"
        assert data["total"] == "28.35"
        assert data["currency"] == "USD"
        assert data["formatted_total"] == "$28.35"

    @pytest.mark.parametrize(
        "argv",
        [
            ["--price", "-5", "--qty", "2"],
            ["--price", "10", "--qty", "12", "--tiered", "--discount", "5"],
            ["--price", "10", "--qty", "2", "--tax", "-1"],
            ["--price", "10", "--qty", "2", "--currency", "   "],
        ],
    )
    def test_invalid_inputs_return_exit_code_2(
        self, argv: list[str], capsys: pytest.CaptureFixture[str]
    ) -> None:
        exit_code = main(argv)
        captured = capsys.readouterr()

        assert exit_code == 2
        assert captured.out == ""
        assert captured.err.startswith("Error:")
