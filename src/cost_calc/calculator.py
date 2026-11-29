import math


def calculate_batch_total(
    unit_price: float,
    quantity: int,
    discount_percent: float = 0.0,
    buffer_percent: float = 0.0,
) -> float:
    """Calculate the total cost for a batch with optional discount and buffer.

    Args:
        unit_price: Price per unit (must be >= 0).
        quantity: Number of units (must be an integer >= 0).
        discount_percent: Percentage discount in the range [0, 100].
        buffer_percent: Percentage buffer/contingency (>= 0).

    Returns:
        The calculated total cost as a float.

    Raises:
        ValueError: If any input parameter is outside its valid range.
    """
    if isinstance(unit_price, bool) or not math.isfinite(unit_price) or unit_price < 0:
        raise ValueError("unit_price must be a finite number >= 0")

    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0:
        raise ValueError("quantity must be an integer >= 0")

    if (
        isinstance(discount_percent, bool)
        or not math.isfinite(discount_percent)
        or not (0.0 <= discount_percent <= 100.0)
    ):
        raise ValueError("discount_percent must be between 0 and 100")

    if (
        isinstance(buffer_percent, bool)
        or not math.isfinite(buffer_percent)
        or buffer_percent < 0
    ):
        raise ValueError("buffer_percent must be a finite number >= 0")

    subtotal = unit_price * quantity
    discounted_total = subtotal * (1.0 - discount_percent / 100.0)
    return float(discounted_total * (1.0 + buffer_percent / 100.0))
