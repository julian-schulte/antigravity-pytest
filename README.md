<div align="center">

# 🚀 Antigravity Pytest — Batch Cost Calculator

**Exploring Agentic Coding with Python in Google Antigravity**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![pytest](https://img.shields.io/badge/Tested%20with-pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)](https://docs.pytest.org/)
[![Google Antigravity](https://img.shields.io/badge/Built%20in-Google%20Antigravity-4285F4?style=for-the-badge&logo=google&logoColor=white)](#)
[![AI Vibe Coded](https://img.shields.io/badge/100%25-AI%20Vibe%20Coded-FF6F61?style=for-the-badge&logo=sparkles&logoColor=white)](#-ai-vibe-coded-disclaimer)

</div>

---

> [!IMPORTANT]
> ### ✨ AI Vibe Coded Disclaimer
> This repository is **100% AI vibe coded** as a hands-on experiment to test **agentic coding workflows in Python** using **Google Antigravity**. From scaffolding and configuration to implementation, validation, and unit tests, everything was generated through conversational prompting.

---

## 🎯 About This Project

This small sandbox project demonstrates an end-to-end Python `src/`-layout setup created with an AI coding agent:

- 🧮 **Batch Cost Calculation:** Computes total batch costs with optional percentage **discounts** and **buffers**.
- 🛡️ **Input Validation:** Guards against invalid values (negative numbers, out-of-range discounts, `bool` values, non-integer quantities, and `NaN`/`inf`) by raising descriptive `ValueError` exceptions.
- ✅ **Automated Testing:** Includes a `pytest` suite covering both valid edge cases and parametrized invalid inputs.

---

## 📁 Project Structure

```text
antigravity-pytest/
├── src/
│   └── cost_calc/
│       ├── __init__.py
│       └── calculator.py      # calculate_batch_total() + validation
├── tests/
│   └── test_calculator.py     # pytest unit tests (valid & invalid cases)
├── pyproject.toml             # Build & pytest configuration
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

Install the project with development dependencies:

```bash
pip install -e ".[dev]"
```

### 2. Run the Test Suite

```bash
pytest -v
```

---

## 💻 Usage Example

```python
from cost_calc.calculator import calculate_batch_total

total = calculate_batch_total(
    unit_price=10.0,
    quantity=3,
    discount_percent=10.0,
    buffer_percent=5.0,
)
print(f"Batch total: {total:.2f}")  # Batch total: 28.35
```

### Validation Rules

| Parameter | Type | Valid Range | On Invalid Input |
| :--- | :--- | :--- | :--- |
| `unit_price` | `float` | `>= 0` (finite, non-bool) | `ValueError` |
| `quantity` | `int` | `>= 0` (integer, non-bool) | `ValueError` |
| `discount_percent` | `float` | `0.0` to `100.0` (finite, non-bool) | `ValueError` |
| `buffer_percent` | `float` | `>= 0.0` (finite, non-bool) | `ValueError` |

---

> [!TIP]
> Want to experiment further? Try asking Google Antigravity to add CLI support, currency formatting, or a GitHub Actions workflow for automated `pytest` runs!
