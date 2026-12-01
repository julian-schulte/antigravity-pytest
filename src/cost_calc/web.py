from decimal import Decimal
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from cost_calc.calculator import (
    DEFAULT_DISCOUNT_TIERS,
    NumberInput,
    calculate_batch_breakdown,
)

STATIC_DIR = Path(__file__).resolve().parent / "static"


class CalculateRequest(BaseModel):
    """Input payload for batch cost calculation."""

    unit_price: NumberInput
    quantity: int
    discount_percent: NumberInput = Decimal(0)
    buffer_percent: NumberInput = Decimal(0)
    tax_percent: NumberInput = Decimal(0)
    use_tiers: bool = False
    currency: str = "EUR"


class CalculateResponse(BaseModel):
    """Serialized cost breakdown returned by the API."""

    unit_price: str
    quantity: int
    subtotal: str
    discount_percent: str
    discount_amount: str
    buffer_percent: str
    buffer_amount: str
    tax_percent: str
    tax_amount: str
    total: str
    currency: str
    formatted_total: str


class TierItem(BaseModel):
    """Single discount tier threshold."""

    min_quantity: int
    discount_percent: str


app = FastAPI(
    title="Batch Cost Calculator",
    description="Decimal-accurate batch cost calculator with tiered discounts and tax.",
    version="0.1.0",
)


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    """Serve the interactive single-page Web GUI."""
    html_path = STATIC_DIR / "index.html"
    return HTMLResponse(content=html_path.read_text(encoding="utf-8"))


@app.get("/api/tiers", response_model=list[TierItem])
def list_tiers() -> list[TierItem]:
    """Return the default quantity-based discount tiers."""
    return [
        TierItem(min_quantity=min_qty, discount_percent=str(discount))
        for min_qty, discount in DEFAULT_DISCOUNT_TIERS
    ]


@app.post("/api/calculate", response_model=CalculateResponse)
def calculate(payload: CalculateRequest) -> CalculateResponse:
    """Calculate a full batch cost breakdown."""
    try:
        breakdown = calculate_batch_breakdown(
            unit_price=payload.unit_price,
            quantity=payload.quantity,
            discount_percent=Decimal(0) if payload.use_tiers else payload.discount_percent,
            buffer_percent=payload.buffer_percent,
            tax_percent=payload.tax_percent,
            use_tiers=payload.use_tiers,
        )
        formatted_total = breakdown.format_total(payload.currency)
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return CalculateResponse(
        unit_price=str(breakdown.unit_price),
        quantity=breakdown.quantity,
        subtotal=str(breakdown.subtotal),
        discount_percent=str(breakdown.discount_percent),
        discount_amount=str(breakdown.discount_amount),
        buffer_percent=str(breakdown.buffer_percent),
        buffer_amount=str(breakdown.buffer_amount),
        tax_percent=str(breakdown.tax_percent),
        tax_amount=str(breakdown.tax_amount),
        total=str(breakdown.total),
        currency=payload.currency.strip().upper(),
        formatted_total=formatted_total,
    )


def run_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    """Launch the local FastAPI web server."""
    uvicorn.run(app, host=host, port=port)
