import pandas as pd

from src.cleaning import (
    clean_text,
    clean_email,
    clean_phone,
    clean_date,
    clean_amount
)


def test_clean_text_removes_whitespace():
    assert clean_text("  Naresh  ") == "Naresh"


def test_clean_text_returns_none_for_empty_value():
    assert clean_text("   ") is None


def test_clean_email_normalizes_email():
    assert clean_email("  NARESH@GMAIL.COM  ") == "naresh@gmail.com"


def test_clean_email_rejects_invalid_email():
    assert clean_email("naresh@gmail") is None


def test_clean_phone_removes_special_characters():
    assert clean_phone("+91-98765-43210") == "919876543210"


def test_clean_phone_rejects_invalid_number():
    assert clean_phone("12345") is None


def test_clean_date_parses_valid_date():
    result = clean_date("2026-11-16")

    assert result == pd.Timestamp("2026-11-16")


def test_clean_date_rejects_invalid_date():
    assert clean_date("invalid-date") is None


def test_clean_amount_converts_currency():
    assert clean_amount("$12,500") == 12500.0


def test_clean_amount_rejects_negative_amount():
    assert clean_amount("-500") is None