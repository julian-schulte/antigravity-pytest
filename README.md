<div align="center">

# 🚀 Antigravity Pytest — Batch Cost Calculator

**Exploring Agentic Coding with Python in Google Antigravity**

[![Python](https://img.shields.io/badge/Python-3.10%2B%20(CI%203.15)-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![pytest](https://img.shields.io/badge/Tested%20with-pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)](https://docs.pytest.org/)
[![Ruff](https://img.shields.io/badge/Linted%20with-Ruff-D7FF64?style=for-the-badge&logo=ruff&logoColor=black)](https://docs.astral.sh/ruff/)
[![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/ci.yml)
[![Google Antigravity](https://img.shields.io/badge/Built%20in-Google%20Antigravity-4285F4?style=for-the-badge&logo=google&logoColor=white)](#)
[![AI Vibe Coded](https://img.shields.io/badge/100%25-AI%20Vibe%20Coded-FF6F61?style=for-the-badge&logo=sparkles&logoColor=white)](#-ai-vibe-coded-disclaimer)

</div>

---

> [!IMPORTANT]
> ### ✨ AI Vibe Coded Disclaimer
> This repository is **100% AI vibe coded** as a hands-on experiment to test **agentic coding workflows in Python** using **Google Antigravity**. From scaffolding, `Decimal` pricing logic, and CI configuration to validation and unit tests, everything was generated through conversational prompting.

---

## 🎯 About This Project

This sandbox project demonstrates an end-to-end Python `src/`-layout setup built with an AI coding agent:

- 💰 **Exact `Decimal` Arithmetic:** Uses `decimal.Decimal` with `ROUND_HALF_UP` cent rounding (`0.01`) to avoid floating-point precision errors in currency calculations.
- 📊 **Tiered Discounts:** Supports automatic quantity-based discount tiers (`get_tiered_discount` & `calculate_tiered_batch_total`) with customizable thresholds.
- 🛡️ **Strict Input Validation:** Raises descriptive `TypeError` (e.g., `bool`, `None`, non-integer quantities) and `ValueError` (e.g., negative values, out-of-range discounts, `NaN`/`Infinity`, duplicate tier thresholds) exceptions.
- ✅ **Automated Testing & CI:** Features a `pytest` suite with shared fixtures (`conftest.py`) and a GitHub Actions workflow running `ruff check src tests` and `pytest -v` on Python `3.15`.

---

## 📁 Project Structure

```text
antigravity-pytest/
├── .github/
│   └── workflows/
│       └── ci.yml             # GitHub Actions CI (ruff + pytest on Python 3.15)
├── src/
│   └── cost_calc/
│       ├── __init__.py        # Public API exports
│       └── calculator.py      # Decimal batch & tiered discount calculator
├── tests/
│   ├── conftest.py            # Reusable pytest fixtures
│   └── test_calculator.py     # Unit tests (exact cents, tiers, ValueError/TypeError)
├── pyproject.toml             # Build, ruff & pytest configuration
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

Install the project with development dependencies (`pytest` & `ruff`):

```bash
pip install -e ".[dev]"
```

### 2. Run Linting & Tests

```bash
ruff check src tests
pytest -v
```

---

## 💻 Usage Examples

### Standard Batch Calculation (`Decimal`)

```python
from decimal import Decimal
from cost_calc import calculate_batch_total

total = calculate_batch_total(
    unit_price=Decimal("10.00"),
    quantity=3,
    discount_percent=Decimal("10"),
    buffer_percent=Decimal("5"),
)
print(f"Batch total: {total}")  # Batch total: 28.35
```

### Tiered Discount Calculation

Default discount tiers (`DEFAULT_DISCOUNT_TIERS`):

| Minimum Quantity | Discount |
| :---: | :---: |
| `10` | `5%` |
| `50` | `10%` |
| `100` | `15%` |

```python
from decimal import Decimal
from cost_calc import calculate_tiered_batch_total

# Quantity 12 triggers the 5% tier automatically
total = calculate_tiered_batch_total(
    unit_price=Decimal("19.99"),
    quantity=12,
    buffer_percent=Decimal("5"),
)
print(f"Tiered total: {total}")  # Tiered total: 239.28
```

### Validation Rules

| Parameter | Accepted Types | Valid Range | On Invalid Input |
| :--- | :--- | :--- | :--- |
| `unit_price` | `Decimal`, `int`, `float`, `str` | `>= 0` (finite, non-bool) | `TypeError` / `ValueError` |
| `quantity` | `int` | `>= 0` (non-bool) | `TypeError` / `ValueError` |
| `discount_percent` | `Decimal`, `int`, `float`, `str` | `0` to `100` (finite, non-bool) | `TypeError` / `ValueError` |
| `buffer_percent` | `Decimal`, `int`, `float`, `str` | `>= 0` (finite, non-bool) | `TypeError` / `ValueError` |
| `tiers` | `Sequence[tuple[int, NumberInput]]` | Unique `min_quantity >= 1`, discount `0..100` | `TypeError` / `ValueError` |

---

> [!TIP]
> Want to experiment further? Try asking Google Antigravity to add a CLI interface, multi-currency formatting, or test coverage reporting in CI!
