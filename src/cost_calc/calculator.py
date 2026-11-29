import math
from collections.abc import Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

NumberInput = Decimal | int | float | str

ZERO = Decimal(0)
HUNDRED = Decimal(100)
CENT = Decimal("0.01")

DEFAULT_DISCOUNT_TIERS: tuple[tuple[int, Decimal], ...] = (
    (10, Decimal(5)),
    (50, Decimal(10)),
    (100, Decimal(15)),
)


@dataclass(frozen=True, slots=True)
class BatchCostBreakdown:
    """Detailed cost breakdown for a batch calculation."""

    unit_price: Decimal
    quantity: int
    subtotal: Decimal
    discount_percent: Decimal
    discount_amount: Decimal
    buffer_percent: Decimal
    buffer_amount: Decimal
    tax_percent: Decimal
    tax_amount: Decimal
    total: Decimal

    def format_total(self, currency: str = "EUR") -> str:
        """Format the total amount with a currency symbol or ISO code."""
        if not isinstance(currency, str):
            raise TypeError("currency must be a string")
        code = currency.strip().upper()
        if not code:
            raise ValueError("currency must be a non-empty string")
        if code == "EUR":
            return f"{str(self.total).replace('.', ',')} €"
        if code == "USD":
            return f"${self.total}"
        return f"{self.total} {code}"


def _quantize_cent(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def _validate_quantity(quantity: int, name: str = "quantity", *, min_value: int = 0) -> int:
    if isinstance(quantity, bool) or not isinstance(quantity, int):
        raise TypeError(f"{name} must be an integer")
    if quantity < min_value:
        raise ValueError(f"{name} must be >= {min_value}")
    return quantity


def _to_decimal(value: NumberInput, name: str) -> Decimal:
    if isinstance(value, bool):
        raise TypeError(f"{name} must be a numeric value, not bool")

    if isinstance(value, Decimal):
        dec = value
    elif isinstance(value, int):
        dec = Decimal(value)
    elif isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number")
        dec = Decimal(str(value))
    elif isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            raise ValueError(f"{name} must be a valid decimal string")
        try:
            dec = Decimal(stripped)
        except InvalidOperation:
            raise ValueError(f"{name} must be a valid decimal string") from None
    else:
        raise TypeError(f"{name} must be a Decimal, int, float, or str")

    if not dec.is_finite():
        raise ValueError(f"{name} must be a finite number")

    return dec


def calculate_batch_total(
    unit_price: NumberInput,
    quantity: int,
    discount_percent: NumberInput = ZERO,
    buffer_percent: NumberInput = ZERO,
) -> Decimal:
    """Calculate the total cost for a batch using Decimal arithmetic.

    Args:
        unit_price: Price per unit (must be >= 0).
        quantity: Number of units (must be an integer >= 0).
        discount_percent: Percentage discount in the range [0, 100].
        buffer_percent: Percentage buffer/contingency (>= 0).

    Returns:
        The calculated total cost rounded to 2 decimal places (ROUND_HALF_UP).

    Raises:
        TypeError: If any input has an unsupported type.
        ValueError: If any input value is outside its valid range.
    """
    unit_price_dec = _to_decimal(unit_price, "unit_price")
    if unit_price_dec < ZERO:
        raise ValueError("unit_price must be >= 0")

    qty = _validate_quantity(quantity, "quantity", min_value=0)

    discount_dec = _to_decimal(discount_percent, "discount_percent")
    if not (ZERO <= discount_dec <= HUNDRED):
        raise ValueError("discount_percent must be between 0 and 100")

    buffer_dec = _to_decimal(buffer_percent, "buffer_percent")
    if buffer_dec < ZERO:
        raise ValueError("buffer_percent must be >= 0")

    subtotal = unit_price_dec * qty
    discounted_total = subtotal * (Decimal(1) - discount_dec / HUNDRED)
    total = discounted_total * (Decimal(1) + buffer_dec / HUNDRED)
    return _quantize_cent(total)


def get_tiered_discount(
    quantity: int,
    tiers: Sequence[tuple[int, NumberInput]] = DEFAULT_DISCOUNT_TIERS,
) -> Decimal:
    """Determine the applicable discount percentage for a given quantity.

    Args:
        quantity: Number of units (must be an integer >= 0).
        tiers: Sequence of (min_quantity, discount_percent) pairs.

    Returns:
        The highest applicable discount percentage as a Decimal (0 if below all tiers).

    Raises:
        TypeError: If quantity or tiers have invalid types.
        ValueError: If quantity is negative or any tier definition is invalid.
    """
    qty = _validate_quantity(quantity, "quantity", min_value=0)

    if isinstance(tiers, (str, bytes)) or not isinstance(tiers, Sequence):
        raise TypeError("tiers must be a sequence of (min_quantity, discount_percent) pairs")

    normalized_tiers: list[tuple[int, Decimal]] = []
    seen_thresholds: set[int] = set()

    for tier in tiers:
        if isinstance(tier, (str, bytes)) or not isinstance(tier, Sequence):
            raise TypeError("each tier must be a (min_quantity, discount_percent) pair")
        if len(tier) != 2:
            raise ValueError("each tier must contain exactly 2 elements")

        raw_min_qty, raw_discount = tier
        min_qty = _validate_quantity(raw_min_qty, "tier min_quantity", min_value=1)
        if min_qty in seen_thresholds:
            raise ValueError(f"duplicate tier threshold: {min_qty}")
        seen_thresholds.add(min_qty)

        discount = _to_decimal(raw_discount, "tier discount_percent")
        if not (ZERO <= discount <= HUNDRED):
            raise ValueError("tier discount_percent must be between 0 and 100")

        normalized_tiers.append((min_qty, discount))

    applicable_discount = ZERO
    for min_qty, discount in sorted(normalized_tiers, key=lambda item: item[0]):
        if qty >= min_qty:
            applicable_discount = discount

    return applicable_discount


def calculate_tiered_batch_total(
    unit_price: NumberInput,
    quantity: int,
    tiers: Sequence[tuple[int, NumberInput]] = DEFAULT_DISCOUNT_TIERS,
    buffer_percent: NumberInput = ZERO,
) -> Decimal:
    """Calculate the batch total applying the discount tier matching quantity."""
    discount_percent = get_tiered_discount(quantity, tiers=tiers)
    return calculate_batch_total(
        unit_price=unit_price,
        quantity=quantity,
        discount_percent=discount_percent,
        buffer_percent=buffer_percent,
    )


def calculate_batch_breakdown(
    unit_price: NumberInput,
    quantity: int,
    discount_percent: NumberInput = ZERO,
    buffer_percent: NumberInput = ZERO,
    tax_percent: NumberInput = ZERO,
    *,
    use_tiers: bool = False,
    tiers: Sequence[tuple[int, NumberInput]] = DEFAULT_DISCOUNT_TIERS,
) -> BatchCostBreakdown:
    """Calculate a full cost breakdown including optional tiers, buffer, and tax."""
    if not isinstance(use_tiers, bool):
        raise TypeError("use_tiers must be a bool")

    unit_price_dec = _to_decimal(unit_price, "unit_price")
    if unit_price_dec < ZERO:
        raise ValueError("unit_price must be >= 0")

    qty = _validate_quantity(quantity, "quantity", min_value=0)

    discount_dec = _to_decimal(discount_percent, "discount_percent")
    if not (ZERO <= discount_dec <= HUNDRED):
        raise ValueError("discount_percent must be between 0 and 100")

    buffer_dec = _to_decimal(buffer_percent, "buffer_percent")
    if buffer_dec < ZERO:
        raise ValueError("buffer_percent must be >= 0")

    tax_dec = _to_decimal(tax_percent, "tax_percent")
    if tax_dec < ZERO:
        raise ValueError("tax_percent must be >= 0")

    if use_tiers:
        if discount_dec != ZERO:
            raise ValueError("cannot specify both use_tiers=True and a non-zero discount_percent")
        effective_discount = get_tiered_discount(qty, tiers=tiers)
    else:
        effective_discount = discount_dec

    raw_subtotal = unit_price_dec * qty
    raw_discount = raw_subtotal * (effective_discount / HUNDRED)
    raw_discounted = raw_subtotal - raw_discount
    raw_buffer = raw_discounted * (buffer_dec / HUNDRED)
    raw_pre_tax = raw_discounted + raw_buffer
    raw_tax = raw_pre_tax * (tax_dec / HUNDRED)
    raw_total = raw_pre_tax + raw_tax

    return BatchCostBreakdown(
        unit_price=unit_price_dec,
        quantity=qty,
        subtotal=_quantize_cent(raw_subtotal),
        discount_percent=effective_discount,
        discount_amount=_quantize_cent(raw_discount),
        buffer_percent=buffer_dec,
        buffer_amount=_quantize_cent(raw_buffer),
        tax_percent=tax_dec,
        tax_amount=_quantize_cent(raw_tax),
        total=_quantize_cent(raw_total),
    )
