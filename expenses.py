"""Command-line expense tracker (standard library only).

Expenses live in memory as a list of dictionaries. All logic is in small
functions that receive the list as an argument; there is no global mutable
state.
"""

import datetime as dt
import re
from collections import defaultdict
from collections.abc import Callable, Sequence
from decimal import Decimal
from typing import Literal, TypedDict

MAX_AMOUNT = Decimal("1000000")
MAX_CATEGORY_LEN = 20
MAX_NOTE_LEN = 40

DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
AMOUNT_PATTERN = re.compile(r"[+-]?[0-9]+(\.[0-9]+)?")
CATEGORY_PATTERN = re.compile(r"[a-z0-9][a-z0-9 &'-]*")

MENU_PROMPT = "Command (add, list, summary, search, quit): "


class Expense(TypedDict):
    """One recorded expense."""

    date: dt.date
    amount: Decimal
    category: str
    note: str


def parse_date(text: str) -> dt.date:
    """Convert ``YYYY-MM-DD`` text to a date.

    Raises ValueError with a user-friendly message if the text is not a
    real calendar date in that exact format.
    """
    text = text.strip()
    if not DATE_PATTERN.fullmatch(text):
        raise ValueError("Date must look like YYYY-MM-DD, e.g. 2025-01-31.")
    try:
        return dt.datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(f"{text} is not a real calendar date.") from None


def parse_amount(text: str) -> Decimal:
    """Convert text to a positive Decimal with at most two decimal places.

    Raises ValueError for non-numbers, zero/negative values, values above
    MAX_AMOUNT and values with more than two decimal places.
    """
    text = text.strip()
    if not AMOUNT_PATTERN.fullmatch(text):
        raise ValueError("Amount must be a number such as 12.50.")
    amount = Decimal(text)
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    if amount > MAX_AMOUNT:
        raise ValueError(f"Amount must not exceed {MAX_AMOUNT}.")
    cents = amount.quantize(Decimal("0.01"))
    if cents != amount:
        raise ValueError("Amount can have at most two decimal places.")
    return cents


def parse_category(text: str) -> str:
    """Normalise a category name (lower-case, single spaces) and validate it.

    Raises ValueError if it is empty, too long or has unsupported characters.
    """
    category = " ".join(text.split()).lower()
    if not category:
        raise ValueError("Category cannot be empty.")
    if len(category) > MAX_CATEGORY_LEN:
        raise ValueError(
            f"Category must be at most {MAX_CATEGORY_LEN} characters."
        )
    if not CATEGORY_PATTERN.fullmatch(category):
        raise ValueError(
            "Category may only use letters a-z, digits, spaces, & ' and -."
        )
    return category


def parse_note(text: str) -> str:
    """Clean a free-text note: strip, drop control characters, limit length.

    Raises ValueError if the note is empty or longer than MAX_NOTE_LEN.
    """
    printable = "".join(ch for ch in text if ch.isprintable() or ch.isspace())
    note = " ".join(printable.split())
    if not note:
        raise ValueError("Note cannot be empty.")
    if len(note) > MAX_NOTE_LEN:
        raise ValueError(
            f"Note must be at most {MAX_NOTE_LEN} characters "
            f"(you typed {len(note)})."
        )
    return note


def add_expense(
    expenses: list[Expense],
    when: dt.date,
    amount: Decimal,
    category: str,
    note: str,
) -> Expense:
    """Append a new expense (already parsed values) and return it."""
    expense: Expense = {
        "date": when,
        "amount": amount,
        "category": category,
        "note": note,
    }
    expenses.append(expense)
    return expense


def totals_by(
    expenses: Sequence[Expense], key: Literal["category", "month"]
) -> list[tuple[str, Decimal]]:
    """Sum amounts per category or per month (``YYYY-MM``).

    Returns (label, total) pairs sorted from highest to lowest total, with
    ties broken alphabetically. Raises ValueError for an unknown key.
    """
    if key not in ("category", "month"):
        raise ValueError(f"Cannot group by {key!r}.")
    totals: defaultdict[str, Decimal] = defaultdict(Decimal)
    for expense in expenses:
        if key == "category":
            label = expense["category"]
        else:
            label = expense["date"].strftime("%Y-%m")
        totals[label] += expense["amount"]
    return sorted(totals.items(), key=lambda item: (-item[1], item[0]))


def search(expenses: Sequence[Expense], term: str) -> list[Expense]:
    """Return expenses whose note contains ``term`` (case-insensitive).

    Raises ValueError if the term is blank.
    """
    needle = term.strip().casefold()
    if not needle:
        raise ValueError("Search term cannot be empty.")
    return [e for e in expenses if needle in e["note"].casefold()]


def _format_row(cells: Sequence[str], widths: Sequence[int]) -> str:
    """Join cells into one aligned row (numbers right, text left)."""
    aligned = [
        cell.rjust(width) if index in (0, 3) else cell.ljust(width)
        for index, (cell, width) in enumerate(zip(cells, widths))
    ]
    return "  ".join(aligned).rstrip()


def format_table(expenses: Sequence[Expense]) -> str:
    """Render expenses as an aligned text table ending with a total row."""
    if not expenses:
        return "No expenses to show."
    headers = ("#", "Date", "Category", "Amount", "Note")
    rows = [
        (
            str(number),
            e["date"].isoformat(),
            e["category"],
            f"{e['amount']:.2f}",
            e["note"],
        )
        for number, e in enumerate(expenses, start=1)
    ]
    total = sum((e["amount"] for e in expenses), Decimal("0"))
    total_row = ("", "", "TOTAL", f"{total:.2f}", "")
    widths = [
        max(len(row[col]) for row in (headers, *rows, total_row))
        for col in range(len(headers))
    ]
    rule = "  ".join("-" * width for width in widths)
    lines = [_format_row(headers, widths), rule]
    lines += [_format_row(row, widths) for row in rows]
    lines += [rule, _format_row(total_row, widths)]
    return "\n".join(lines)


def format_totals(title: str, totals: Sequence[tuple[str, Decimal]]) -> str:
    """Render (label, total) pairs under a title, with amounts aligned."""
    if not totals:
        return f"{title}\n  (nothing yet)"
    label_width = max(len(label) for label, _ in totals)
    amount_width = max(len(f"{amount:.2f}") for _, amount in totals)
    lines = [title]
    for label, amount in totals:
        lines.append(
            f"  {label.ljust(label_width)}  {amount:>{amount_width}.2f}"
        )
    return "\n".join(lines)


def prompt_field[T](label: str, parser: Callable[[str], T]) -> T:
    """Ask for one field until ``parser`` accepts the answer."""
    while True:
        answer = input(f"  {label}: ")
        try:
            return parser(answer)
        except ValueError as error:
            print(f"  ! {error}")


def sorted_by_date(expenses: Sequence[Expense]) -> list[Expense]:
    """Return expenses ordered by date (stable for equal dates)."""
    return sorted(expenses, key=lambda e: e["date"])


def handle_add(expenses: list[Expense]) -> None:
    """Prompt for every field and record a new expense."""
    when = prompt_field("Date (YYYY-MM-DD)", parse_date)
    amount = prompt_field("Amount", parse_amount)
    category = prompt_field("Category", parse_category)
    note = prompt_field("Note", parse_note)
    add_expense(expenses, when, amount, category, note)
    print(f"  Added: {when.isoformat()} {amount:.2f} {category} - {note}")


def handle_search(expenses: list[Expense]) -> None:
    """Prompt for a keyword and print the matching expenses."""
    term = prompt_field("Keyword", str.strip)
    try:
        matches = search(sorted_by_date(expenses), term)
    except ValueError as error:
        print(f"  ! {error}")
        return
    if matches:
        print(format_table(matches))
    else:
        print(f"No expenses with a note containing {term!r}.")


def handle_summary(expenses: list[Expense]) -> None:
    """Print totals per category and per month, highest first."""
    if not expenses:
        print("No expenses to summarise.")
        return
    print(format_totals("By category", totals_by(expenses, "category")))
    print()
    print(format_totals("By month", totals_by(expenses, "month")))


def main() -> None:
    """Run the interactive menu loop."""
    expenses: list[Expense] = []
    print("Expense Tracker")
    try:
        while True:
            command = input(f"\n{MENU_PROMPT}").strip().lower()
            match command:
                case "add":
                    handle_add(expenses)
                case "list":
                    print(format_table(sorted_by_date(expenses)))
                case "summary":
                    handle_summary(expenses)
                case "search":
                    handle_search(expenses)
                case "quit":
                    break
                case "":
                    continue
                case _:
                    print(f"Unknown command {command[:20]!r}. "
                          "Choose add, list, summary, search or quit.")
    except (EOFError, KeyboardInterrupt):
        print()
    print("Goodbye!")


if __name__ == "__main__":
    main()
