"""Assertion checks for expenses.py. Run with: python checks.py"""

import datetime as dt
from collections.abc import Callable
from decimal import Decimal

from expenses import (
    Expense,
    add_expense,
    format_table,
    parse_amount,
    parse_category,
    parse_date,
    parse_note,
    search,
    totals_by,
)

SAMPLE = [
    ("2025-01-03", "12.50", "food", "Lunch with team"),
    ("2025-01-05", "45.00", "transport", "Monthly bus pass"),
    ("2025-01-12", "89.99", "shopping", "Running shoes"),
    ("2025-01-20", "23.75", "food", "Groceries"),
    ("2025-02-02", "15.00", "entertainment", "Movie tickets"),
    ("2025-02-07", "60.25", "food", "Dinner out"),
    ("2025-02-14", "32.00", "entertainment", "Board game night"),
    ("2025-02-20", "18.40", "transport", "Taxi to airport"),
    ("2025-03-01", "120.00", "utilities", "Electricity bill"),
    ("2025-03-04", "9.99", "food", "Coffee beans"),
]


def build_sample() -> list[Expense]:
    """Return an expense list filled with the sample data."""
    expenses: list[Expense] = []
    for date_text, amount, category, note in SAMPLE:
        add_expense(
            expenses,
            parse_date(date_text),
            parse_amount(amount),
            parse_category(category),
            parse_note(note),
        )
    return expenses


def rejects(func: Callable[[str], object], text: str) -> bool:
    """Return True if ``func(text)`` raises ValueError."""
    try:
        func(text)
    except ValueError:
        return True
    return False


def bad_group(key: str) -> object:
    """Call totals_by with an arbitrary (possibly invalid) key."""
    return totals_by([], key)  # type: ignore[arg-type]


def main() -> None:
    """Run every check; an AssertionError means something is wrong."""
    expenses = build_sample()

    # Parsing: valid input
    assert parse_date(" 2024-02-29 ") == dt.date(2024, 2, 29)
    assert parse_amount("12.5") == Decimal("12.50")
    assert parse_category("  Eating   OUT ") == "eating out"
    assert parse_note("  lunch \t with\x1b team ") == "lunch with team"

    # Parsing: invalid input is rejected
    assert rejects(parse_date, "2025-02-30")
    assert rejects(parse_date, "31/01/2025")
    assert rejects(parse_date, "")
    assert rejects(parse_amount, "-5")
    assert rejects(parse_amount, "0")
    assert rejects(parse_amount, "abc")
    assert rejects(parse_amount, "NaN")
    assert rejects(parse_amount, "1e3")
    assert rejects(parse_amount, "10.999")
    assert rejects(parse_amount, "99999999")
    assert rejects(parse_category, "   ")
    assert rejects(parse_category, "x" * 21)
    assert rejects(parse_note, "")
    assert rejects(parse_note, "n" * 41)

    # Totals match a hand calculation
    assert len(expenses) == 10
    assert totals_by(expenses, "category") == [
        ("utilities", Decimal("120.00")),
        ("food", Decimal("106.49")),
        ("shopping", Decimal("89.99")),
        ("transport", Decimal("63.40")),
        ("entertainment", Decimal("47.00")),
    ]
    assert totals_by(expenses, "month") == [
        ("2025-01", Decimal("171.24")),
        ("2025-03", Decimal("129.99")),
        ("2025-02", Decimal("125.65")),
    ]
    assert totals_by([], "category") == []
    assert rejects(bad_group, "year")

    # Search: case-insensitive substring on the note
    assert [e["note"] for e in search(expenses, "DINNER")] == ["Dinner out"]
    assert len(search(expenses, "o")) == 8
    assert search(expenses, "nothing matches this") == []
    assert rejects(lambda term: search(expenses, term), "   ")

    # Table output has the right header and ends with the right total
    table = format_table(expenses).splitlines()
    assert table[-1].split() == ["TOTAL", "426.88"]
    assert table[0].split() == ["#", "Date", "Category", "Amount", "Note"]
    assert format_table([]) == "No expenses to show."

    print("All checks passed.")


if __name__ == "__main__":
    main()
