import math
from decimal import Decimal
from typing import Any

import pytest

from cost_calc import (
    calculate_batch_total,
    calculate_tiered_batch_total,
    get_tiered_discount,
)


class TestCalculateBatchTotalValid:
    def test_exact_cent_decimal_arithmetic(self) -> None:
        assert calculate_batch_total(Decimal("0.10"), 3) == Decimal("0.30")
        assert calculate_batch_total(Decimal("19.99"), 3) == Decimal("59.97")

    def test_with_discount_and_buffer(self) -> None:
        result = calculate_batch_total(
            Decimal("10.00"),
            3,
            discount_percent=Decimal(10),
            buffer_percent=Decimal(5),
        )
        assert result == Decimal("28.35")
        assert isinstance(result, Decimal)

    @pytest.mark.parametrize(
        ("unit_price", "expected"),
        [
            (Decimal("0.005"), Decimal("0.01")),
            (Decimal("2.345"), Decimal("2.35")),
            (Decimal("2.344"), Decimal("2.34")),
        ],
    )
    def test_round_half_up_behavior(self, unit_price: Decimal, expected: Decimal) -> None:
        assert calculate_batch_total(unit_price, 1) == expected

    def test_rounding_after_discount(self) -> None:
        result = calculate_batch_total(Decimal("1.00"), 1, discount_percent=Decimal("33.333"))
        assert result == Decimal("0.67")

    @pytest.mark.parametrize(
        ("unit_price", "discount_percent", "buffer_percent", "expected"),
        [
            (10, 0, 0, Decimal("20.00")),
            ("10.50", "10", "5", Decimal("19.85")),
            (10.0, 25.0, 0.0, Decimal("15.00")),
            (Decimal("10.00"), Decimal(0), Decimal(0), Decimal("20.00")),
        ],
    )
    def test_supported_numeric_input_types(
        self,
        unit_price: Decimal | float | str,
        discount_percent: Decimal | float | str,
        buffer_percent: Decimal | float | str,
        expected: Decimal,
    ) -> None:
        result = calculate_batch_total(
            unit_price,
            2,
            discount_percent=discount_percent,
            buffer_percent=buffer_percent,
        )
        assert result == expected
        assert isinstance(result, Decimal)

    def test_zero_edge_cases(self) -> None:
        assert calculate_batch_total(Decimal("19.99"), 0, Decimal(15), Decimal(10)) == Decimal(
            "0.00"
        )
        assert calculate_batch_total(Decimal("0.00"), 10, Decimal(10), Decimal(20)) == Decimal(
            "0.00"
        )
        assert calculate_batch_total(Decimal("50.00"), 3, Decimal(100), Decimal(15)) == Decimal(
            "0.00"
        )


class TestCalculateBatchTotalInvalid:
    @pytest.mark.parametrize(
        "unit_price",
        [
            Decimal("-0.01"),
            -10,
            -0.5,
            "-1.00",
            "",
            "abc",
            Decimal("NaN"),
            Decimal("Infinity"),
            Decimal("-Infinity"),
            math.nan,
            math.inf,
            -math.inf,
        ],
    )
    def test_invalid_unit_price_raises_value_error(self, unit_price: Any) -> None:
        with pytest.raises(ValueError, match="unit_price"):
            calculate_batch_total(unit_price, 5)

    @pytest.mark.parametrize("unit_price", [None, True, False, [10], {"price": 10}])
    def test_invalid_unit_price_type_raises_type_error(self, unit_price: Any) -> None:
        with pytest.raises(TypeError, match="unit_price"):
            calculate_batch_total(unit_price, 5)

    @pytest.mark.parametrize("quantity", [-1, -100])
    def test_negative_quantity_raises_value_error(self, quantity: int) -> None:
        with pytest.raises(ValueError, match="quantity"):
            calculate_batch_total(Decimal("10.00"), quantity)

    @pytest.mark.parametrize("quantity", [2.5, "5", Decimal(5), None, True, False])
    def test_invalid_quantity_type_raises_type_error(self, quantity: Any) -> None:
        with pytest.raises(TypeError, match="quantity"):
            calculate_batch_total(Decimal("10.00"), quantity)

    @pytest.mark.parametrize(
        "discount_percent",
        [
            Decimal("-0.01"),
            Decimal("100.01"),
            150,
            "-5",
            "not-a-number",
            Decimal("NaN"),
            Decimal("Infinity"),
        ],
    )
    def test_invalid_discount_percent_raises_value_error(self, discount_percent: Any) -> None:
        with pytest.raises(ValueError, match="discount_percent"):
            calculate_batch_total(Decimal("10.00"), 5, discount_percent=discount_percent)

    @pytest.mark.parametrize("discount_percent", [None, True, []])
    def test_invalid_discount_percent_type_raises_type_error(self, discount_percent: Any) -> None:
        with pytest.raises(TypeError, match="discount_percent"):
            calculate_batch_total(Decimal("10.00"), 5, discount_percent=discount_percent)

    @pytest.mark.parametrize(
        "buffer_percent",
        [Decimal("-0.01"), -20, "invalid", Decimal("NaN"), Decimal("Infinity")],
    )
    def test_invalid_buffer_percent_raises_value_error(self, buffer_percent: Any) -> None:
        with pytest.raises(ValueError, match="buffer_percent"):
            calculate_batch_total(Decimal("10.00"), 5, buffer_percent=buffer_percent)

    @pytest.mark.parametrize("buffer_percent", [None, False, {}])
    def test_invalid_buffer_percent_type_raises_type_error(self, buffer_percent: Any) -> None:
        with pytest.raises(TypeError, match="buffer_percent"):
            calculate_batch_total(Decimal("10.00"), 5, buffer_percent=buffer_percent)


class TestTieredDiscounts:
    @pytest.mark.parametrize(
        ("quantity", "expected_discount"),
        [
            (0, Decimal(0)),
            (1, Decimal(0)),
            (9, Decimal(0)),
            (10, Decimal(5)),
            (49, Decimal(5)),
            (50, Decimal(10)),
            (99, Decimal(10)),
            (100, Decimal(15)),
            (250, Decimal(15)),
        ],
    )
    def test_default_tier_boundaries(
        self,
        default_tiers: tuple[tuple[int, Decimal], ...],
        quantity: int,
        expected_discount: Decimal,
    ) -> None:
        assert get_tiered_discount(quantity, tiers=default_tiers) == expected_discount

    @pytest.mark.parametrize(
        ("quantity", "expected_discount"),
        [
            (4, Decimal(0)),
            (5, Decimal("2.5")),
            (24, Decimal("2.5")),
            (25, Decimal("12.5")),
            (99, Decimal("12.5")),
            (100, Decimal(20)),
        ],
    )
    def test_unsorted_custom_tiers(
        self,
        custom_tiers: tuple[tuple[int, Decimal], ...],
        quantity: int,
        expected_discount: Decimal,
    ) -> None:
        assert get_tiered_discount(quantity, tiers=custom_tiers) == expected_discount

    def test_empty_tiers_returns_zero_discount(self) -> None:
        assert get_tiered_discount(50, tiers=()) == Decimal(0)

    def test_calculate_tiered_batch_total_with_fixture(
        self,
        sample_batch: dict[str, Any],
        default_tiers: tuple[tuple[int, Decimal], ...],
    ) -> None:
        # 19.99 * 12 = 239.88 -> -5% = 227.886 -> +5% = 239.2803 -> 239.28
        result = calculate_tiered_batch_total(
            unit_price=sample_batch["unit_price"],
            quantity=sample_batch["quantity"],
            tiers=default_tiers,
            buffer_percent=sample_batch["buffer_percent"],
        )
        assert result == Decimal("239.28")

    @pytest.mark.parametrize(
        "invalid_tiers",
        [
            [(0, Decimal(5))],
            [(-5, Decimal(5))],
            [(10, Decimal(5)), (10, Decimal(10))],
            [(10, Decimal(-1))],
            [(10, Decimal(101))],
            [(10,)],
        ],
    )
    def test_invalid_tier_values_raise_value_error(self, invalid_tiers: Any) -> None:
        with pytest.raises(ValueError):
            get_tiered_discount(20, tiers=invalid_tiers)

    @pytest.mark.parametrize(
        "invalid_tiers",
        [
            None,
            "10:5",
            [(10.5, Decimal(5))],
            [(True, Decimal(5))],
            [(10, None)],
            [123],
        ],
    )
    def test_invalid_tier_types_raise_type_error(self, invalid_tiers: Any) -> None:
        with pytest.raises(TypeError):
            get_tiered_discount(20, tiers=invalid_tiers)
