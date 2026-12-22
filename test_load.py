from load import to_rows
from datetime import date
from load import DEFAULT_START, next_start

def test_to_rows_maps_quote_to_currency():
    data = [{"date": "2026-12-14", "base": "EUR", "quote": "GBP", "rate": 0.8}]

    assert to_rows(data) == [("2026-12-14", "EUR", "GBP", 0.8)]

def test_to_rows_skips_base_against_itself():
    data = [{"date": "2026-12-14", "base": "EUR", "quote": "EUR", "rate": 1}]

    assert to_rows(data) == []

def test_next_start_uses_default_on_empty_table():
    assert next_start(None) == DEFAULT_START

def test_next_start_looks_back_a_few_days():
    assert next_start(date(2026, 12, 21)) == "2026-12-18"