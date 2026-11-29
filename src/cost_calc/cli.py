import argparse
import json
import sys
from collections.abc import Sequence

from cost_calc.calculator import BatchCostBreakdown, calculate_batch_breakdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cost-calc",
        description="Calculate batch costs with optional discounts, tiers, buffer, and tax.",
    )
    parser.add_argument("--price", required=True, help="Unit price (e.g. 19.99)")
    parser.add_argument("--qty", required=True, type=int, help="Quantity (integer >= 0)")
    parser.add_argument("--discount", default="0", help="Manual discount percent (0-100)")
    parser.add_argument(
        "--tiered",
        action="store_true",
        help="Apply default quantity-based discount tiers instead of --discount",
    )
    parser.add_argument("--buffer", default="0", help="Buffer/contingency percent (>= 0)")
    parser.add_argument("--tax", default="0", help="Tax/VAT percent (>= 0)")
    parser.add_argument("--currency", default="EUR", help="Currency code (default: EUR)")
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Output breakdown as JSON",
    )
    return parser


def _format_text_report(breakdown: BatchCostBreakdown, currency: str) -> str:
    formatted_total = breakdown.format_total(currency)
    lines = [
        f"Unit price:  {breakdown.unit_price}",
        f"Quantity:    {breakdown.quantity}",
        f"Subtotal:    {breakdown.subtotal}",
        f"Discount:   -{breakdown.discount_amount} ({breakdown.discount_percent}%)",
        f"Buffer:     +{breakdown.buffer_amount} ({breakdown.buffer_percent}%)",
        f"Tax:        +{breakdown.tax_amount} ({breakdown.tax_percent}%)",
        f"Total:       {formatted_total}",
    ]
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        breakdown = calculate_batch_breakdown(
            unit_price=args.price,
            quantity=args.qty,
            discount_percent=args.discount,
            buffer_percent=args.buffer,
            tax_percent=args.tax,
            use_tiers=args.tiered,
        )
        formatted_total = breakdown.format_total(args.currency)
    except (ValueError, TypeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.as_json:
        payload = {
            "unit_price": str(breakdown.unit_price),
            "quantity": breakdown.quantity,
            "subtotal": str(breakdown.subtotal),
            "discount_percent": str(breakdown.discount_percent),
            "discount_amount": str(breakdown.discount_amount),
            "buffer_percent": str(breakdown.buffer_percent),
            "buffer_amount": str(breakdown.buffer_amount),
            "tax_percent": str(breakdown.tax_percent),
            "tax_amount": str(breakdown.tax_amount),
            "total": str(breakdown.total),
            "currency": args.currency.strip().upper(),
            "formatted_total": formatted_total,
        }
        print(json.dumps(payload, indent=2))
    else:
        print(_format_text_report(breakdown, args.currency))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
