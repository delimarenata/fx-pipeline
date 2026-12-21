from load import to_rows


def test_to_rows_creates_one_row_per_currency():
    data = {
        "date": "2026-12-21",
        "base": "EUR",
        "rates": {"USD": 1.1, "GBP": 0.8},
    }

    assert to_rows(data) == [
        ("2026-12-21", "EUR", "USD", 1.1),
        ("2026-12-21", "EUR", "GBP", 0.8),
    ]