<div align="center">

# 🚀 Antigravity Pytest — Batch Cost Calculator

**Exploring Agentic Coding with Python in Google Antigravity**

[![Python](https://img.shields.io/badge/Python-3.10%2B%20(CI%203.15)-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![pytest](https://img.shields.io/badge/Tested%20with-pytest%20%2B%20Hypothesis-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)](https://docs.pytest.org/)
[![Ruff](https://img.shields.io/badge/Linted%20with-Ruff-D7FF64?style=for-the-badge&logo=ruff&logoColor=black)](https://docs.astral.sh/ruff/)
[![mypy](https://img.shields.io/badge/Type--Checked-mypy%20strict-2A6DB2?style=for-the-badge&logo=python&logoColor=white)](https://mypy-lang.org/)
[![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/ci.yml)
[![Google Antigravity](https://img.shields.io/badge/Built%20in-Google%20Antigravity-4285F4?style=for-the-badge&logo=google&logoColor=white)](#)
[![AI Vibe Coded](https://img.shields.io/badge/100%25-AI%20Vibe%20Coded-FF6F61?style=for-the-badge&logo=sparkles&logoColor=white)](#-ai-vibe-coded-disclaimer)

</div>

---

> [!IMPORTANT]
> ### ✨ AI Vibe Coded Disclaimer
> This repository is **100% AI vibe coded** as a hands-on experiment to test **agentic coding workflows in Python** using **Google Antigravity**. From scaffolding, `Decimal` pricing logic, CLI tooling, and CI quality gates to property-based tests, everything was generated through conversational prompting.

---

## 🎯 About This Project

This sandbox project demonstrates an end-to-end Python `src/`-layout setup built with an AI coding agent:

- 💰 **Exact `Decimal` Arithmetic:** Uses `decimal.Decimal` with `ROUND_HALF_UP` cent rounding (`0.01`) to avoid floating-point precision errors in currency calculations.
- 🧾 **Structured Cost Breakdown & Tax:** Returns a frozen `BatchCostBreakdown` dataclass with subtotal, discount, buffer, optional tax/VAT, total, and currency formatting (`EUR`, `USD`, or any ISO code).
- 📊 **Tiered Discounts:** Supports automatic quantity-based discount tiers (`get_tiered_discount`, `calculate_tiered_batch_total`, and `calculate_batch_breakdown(..., use_tiers=True)`).
- 🖥️ **Built-in CLI (`cost-calc`):** Ready-to-use terminal command with human-readable and `--json` output modes.
- 🌐 **Interactive Web GUI (`cost-calc-web`):** Local FastAPI web app with live breakdown updates, preset buttons, active tier highlights, currency switcher, and one-click JSON copy.
- 🛡️ **Strict Quality Gates:** Enforces `ruff check`, `mypy --strict`, `pytest` + `hypothesis` property-based tests, and `>= 95%` test coverage via GitHub Actions on Python `3.15`.

---

## 📁 Project Structure

```text
antigravity-pytest/
├── .github/
│   └── workflows/
│       └── ci.yml             # GitHub Actions CI (ruff, mypy, pytest + coverage)
├── src/
│   └── cost_calc/
│       ├── __init__.py        # Public API exports
│       ├── calculator.py      # Decimal calculator, tiers & BatchCostBreakdown
│       ├── cli.py             # CLI entrypoint (`cost-calc`)
│       ├── web.py             # FastAPI backend & Web GUI server (`cost-calc-web`)
│       └── static/
│           └── index.html     # Responsive single-page Web GUI
├── tests/
│   ├── conftest.py            # Reusable pytest fixtures
│   ├── test_calculator.py     # Unit tests (cents, tiers, breakdown, errors)
│   ├── test_cli.py            # CLI tests (text, JSON, exit codes)
│   ├── test_properties.py     # Hypothesis property-based invariant tests
│   └── test_web.py            # FastAPI TestClient API & GUI tests
├── pyproject.toml             # Build, scripts, ruff, mypy, pytest & coverage config
├── .gitignore
└── README.md
```

---

## ⚙️ Quick Start

### 1. Create a Virtual Environment & Install Dependencies

```bash
python -m venv .venv
```

Activate the environment:

| OS / Shell | Command |
| :--- | :--- |
| **Windows (PowerShell)** | `.venv\Scripts\Activate.ps1` |
| **macOS / Linux** | `source .venv/bin/activate` |

Install the project with all development & quality-gate tools:

```bash
pip install -e ".[dev]"
```

### 2. Run Quality Checks & Tests

```bash
ruff check src tests
mypy src tests
pytest -v --cov=cost_calc --cov-report=term-missing --cov-fail-under=95
```

---

## 💻 Usage Examples

### Web GUI (`cost-calc-web`)

Start the local FastAPI server and open `http://127.0.0.1:8000` in your browser:

```bash
cost-calc-web
```

### CLI (`cost-calc`)

```bash
# Formatted breakdown with default tiers, 5% buffer, and 19% VAT
cost-calc --price 19.99 --qty 12 --tiered --buffer 5 --tax 19

# Machine-readable JSON output in USD
cost-calc --price 10.00 --qty 3 --discount 10 --buffer 5 --currency USD --json
```

### Python API (`BatchCostBreakdown`)

```python
from decimal import Decimal
from cost_calc import calculate_batch_breakdown

breakdown = calculate_batch_breakdown(
    unit_price=Decimal("19.99"),
    quantity=12,
    buffer_percent=Decimal(5),
    tax_percent=Decimal(19),
    use_tiers=True,
)
print(breakdown.total)               # 284.74
print(breakdown.format_total("EUR")) # 284,74 €
```

### Default Discount Tiers (`DEFAULT_DISCOUNT_TIERS`)

| Minimum Quantity | Discount |
| :---: | :---: |
| `10` | `5%` |
| `50` | `10%` |
| `100` | `15%` |

### Validation Rules

| Parameter | Accepted Types | Valid Range | On Invalid Input |
| :--- | :--- | :--- | :--- |
| `unit_price` | `Decimal`, `int`, `float`, `str` | `>= 0` (finite, non-bool) | `TypeError` / `ValueError` |
| `quantity` | `int` | `>= 0` (non-bool) | `TypeError` / `ValueError` |
| `discount_percent` | `Decimal`, `int`, `float`, `str` | `0` to `100` (finite, non-bool) | `TypeError` / `ValueError` |
| `buffer_percent` | `Decimal`, `int`, `float`, `str` | `>= 0` (finite, non-bool) | `TypeError` / `ValueError` |
| `tax_percent` | `Decimal`, `int`, `float`, `str` | `>= 0` (finite, non-bool) | `TypeError` / `ValueError` |
| `tiers` | `Sequence[tuple[int, NumberInput]]` | Unique `min_quantity >= 1`, discount `0..100` | `TypeError` / `ValueError` |
