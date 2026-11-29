from decimal import Decimal
from typing import Any

import pytest

from cost_calc import DEFAULT_DISCOUNT_TIERS


@pytest.fixture
def default_tiers() -> tuple[tuple[int, Decimal], ...]:
    return DEFAULT_DISCOUNT_TIERS


@pytest.fixture
def custom_tiers() -> tuple[tuple[int, Decimal], ...]:
    """Unsorted custom discount tiers to verify threshold sorting and boundaries."""
    return (
        (25, Decimal("12.5")),
        (5, Decimal("2.5")),
        (100, Decimal(20)),
    )


@pytest.fixture
def sample_batch() -> dict[str, Any]:
    return {
        "unit_price": Decimal("19.99"),
        "quantity": 12,
        "buffer_percent": Decimal(5),
    }
