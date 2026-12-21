from load import to_rows

def test_to_rows_maps_quote_to_currency():
    data = [{"date": "2026-12-14", "base": "EUR", "quote": "GBP", "rate": 0.8}]

    assert to_rows(data) == [("2026-12-14", "EUR", "GBP", 0.8)]

def test_to_rows_skips_base_against_itself():
    data = [{"date": "2026-12-14", "base": "EUR", "quote": "EUR", "rate": 1}]

    assert to_rows(data) == []