import math

import pytest

from cost_calc.calculator import calculate_batch_total


class TestCalculateBatchTotalValid:
    def test_basic_calculation_without_discount_or_buffer(self) -> None:
        assert calculate_batch_total(10.0, 5) == pytest.approx(50.0)

    def test_with_discount_only(self) -> None:
        assert calculate_batch_total(20.0, 4, discount_percent=25.0) == pytest.approx(60.0)

    def test_with_buffer_only(self) -> None:
        assert calculate_batch_total(100.0, 2, buffer_percent=10.0) == pytest.approx(220.0)

    def test_with_discount_and_buffer(self) -> None:
        # 10.0 * 3 = 30.0 -> -10% = 27.0 -> +5% = 28.35
        assert calculate_batch_total(
            10.0, 3, discount_percent=10.0, buffer_percent=5.0
        ) == pytest.approx(28.35)

    def test_zero_quantity_returns_zero(self) -> None:
        assert calculate_batch_total(19.99, 0, discount_percent=15.0, buffer_percent=10.0) == pytest.approx(0.0)

    def test_zero_unit_price_returns_zero(self) -> None:
        assert calculate_batch_total(0.0, 10, discount_percent=10.0, buffer_percent=20.0) == pytest.approx(0.0)

    def test_full_discount_returns_zero(self) -> None:
        assert calculate_batch_total(50.0, 3, discount_percent=100.0, buffer_percent=15.0) == pytest.approx(0.0)

    def test_returns_float_type(self) -> None:
        result = calculate_batch_total(10, 2)
        assert isinstance(result, float)
        assert result == pytest.approx(20.0)


class TestCalculateBatchTotalInvalid:
    @pytest.mark.parametrize("unit_price", [-0.01, -100.0, math.nan, math.inf, -math.inf])
    def test_invalid_unit_price_raises_value_error(self, unit_price: float) -> None:
        with pytest.raises(ValueError, match="unit_price"):
            calculate_batch_total(unit_price, 5)

    @pytest.mark.parametrize("quantity", [-1, -10, 2.5, True])
    def test_invalid_quantity_raises_value_error(self, quantity: int) -> None:
        with pytest.raises(ValueError, match="quantity"):
            calculate_batch_total(10.0, quantity)

    @pytest.mark.parametrize("discount_percent", [-0.1, -50.0, 100.01, 150.0, math.nan, math.inf])
    def test_invalid_discount_percent_raises_value_error(self, discount_percent: float) -> None:
        with pytest.raises(ValueError, match="discount_percent"):
            calculate_batch_total(10.0, 5, discount_percent=discount_percent)

    @pytest.mark.parametrize("buffer_percent", [-0.1, -20.0, math.nan, math.inf, -math.inf])
    def test_invalid_buffer_percent_raises_value_error(self, buffer_percent: float) -> None:
        with pytest.raises(ValueError, match="buffer_percent"):
            calculate_batch_total(10.0, 5, buffer_percent=buffer_percent)
