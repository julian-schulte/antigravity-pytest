from decimal import Decimal

from hypothesis import given
from hypothesis import strategies as st

from cost_calc import (
    calculate_batch_breakdown,
    calculate_batch_total,
    calculate_tiered_batch_total,
)

unit_prices = st.decimals(
    min_value=Decimal(0),
    max_value=Decimal(100000),
    allow_nan=False,
    allow_infinity=False,
    places=4,
)
quantities = st.integers(min_value=0, max_value=10_000)
discounts = st.decimals(
    min_value=Decimal(0),
    max_value=Decimal(100),
    allow_nan=False,
    allow_infinity=False,
    places=2,
)
percentages = st.decimals(
    min_value=Decimal(0),
    max_value=Decimal(100),
    allow_nan=False,
    allow_infinity=False,
    places=2,
)


@given(
    unit_price=unit_prices,
    quantity=quantities,
    discount=discounts,
    buffer=percentages,
)
def test_total_is_non_negative_and_quantized_to_cents(
    unit_price: Decimal,
    quantity: int,
    discount: Decimal,
    buffer: Decimal,
) -> None:
    total = calculate_batch_total(unit_price, quantity, discount, buffer)
    assert total >= Decimal("0.00")
    assert total.as_tuple().exponent == -2


@given(
    unit_price=unit_prices,
    quantity=quantities,
    discount_low=discounts,
    discount_high=discounts,
    buffer=percentages,
)
def test_higher_discount_never_increases_total(
    unit_price: Decimal,
    quantity: int,
    discount_low: Decimal,
    discount_high: Decimal,
    buffer: Decimal,
) -> None:
    low, high = sorted((discount_low, discount_high))
    total_low_discount = calculate_batch_total(unit_price, quantity, low, buffer)
    total_high_discount = calculate_batch_total(unit_price, quantity, high, buffer)
    assert total_high_discount <= total_low_discount


@given(
    unit_price=unit_prices,
    quantity=quantities,
    discount=discounts,
    tax_low=percentages,
    tax_high=percentages,
)
def test_higher_tax_never_decreases_breakdown_total(
    unit_price: Decimal,
    quantity: int,
    discount: Decimal,
    tax_low: Decimal,
    tax_high: Decimal,
) -> None:
    low, high = sorted((tax_low, tax_high))
    low_result = calculate_batch_breakdown(
        unit_price, quantity, discount_percent=discount, tax_percent=low
    )
    high_result = calculate_batch_breakdown(
        unit_price, quantity, discount_percent=discount, tax_percent=high
    )
    assert high_result.total >= low_result.total


@given(unit_price=unit_prices, discount=discounts, buffer=percentages, tax=percentages)
def test_zero_quantity_always_gives_zero_total(
    unit_price: Decimal,
    discount: Decimal,
    buffer: Decimal,
    tax: Decimal,
) -> None:
    breakdown = calculate_batch_breakdown(
        unit_price, 0, discount_percent=discount, buffer_percent=buffer, tax_percent=tax
    )
    assert breakdown.total == Decimal("0.00")
    assert breakdown.subtotal == Decimal("0.00")


@given(unit_price=unit_prices, quantity=quantities, buffer=percentages)
def test_tiered_total_matches_breakdown_total(
    unit_price: Decimal,
    quantity: int,
    buffer: Decimal,
) -> None:
    tiered_total = calculate_tiered_batch_total(unit_price, quantity, buffer_percent=buffer)
    breakdown = calculate_batch_breakdown(
        unit_price, quantity, buffer_percent=buffer, use_tiers=True
    )
    assert tiered_total == breakdown.total
