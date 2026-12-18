# Command-Line Expense Tracker

A pure-Python (3.12+, standard library only) expense tracker. Expenses are kept
in memory as a list of dictionaries, so they are lost when you quit
(persistence comes later in the course).

## Run it

```bash
python expenses.py     # start the tracker
python checks.py       # run the assertion checks
```

## Commands

| Command   | What it does                                                    |
|-----------|-----------------------------------------------------------------|
| `add`     | Prompts for date (`YYYY-MM-DD`), amount, category and note      |
| `list`    | Aligned table of all expenses (by date) with a total row        |
| `summary` | Totals per category and per month, highest first                |
| `search`  | Expenses whose note contains a keyword (case-insensitive)       |
| `quit`    | Exit (Ctrl-C / Ctrl-D also exit cleanly)                        |

Invalid input never crashes the program: a clear message is printed and the
same field is asked again.

| Field    | Rules                                                              |
|----------|--------------------------------------------------------------------|
| Date     | Exactly `YYYY-MM-DD`, must be a real calendar date                 |
| Amount   | Number > 0 and <= 1,000,000, at most 2 decimals (no `1e3`, `NaN`)  |
| Category | Letters a-z, digits, spaces, `& ' -`; max 20 chars; stored lower-case |
| Note     | Non-empty, max 40 chars; control characters removed, spaces collapsed |

## Design

* `expenses.py`: small functions `parse_date`, `parse_amount`,
  `parse_category`, `parse_note`, `add_expense`, `totals_by(expenses, key)`,
  `search(expenses, term)`, `format_table`, plus `main()` with the `match`
  menu loop. The expense list is created in `main()` and passed to functions;
  there is no global mutable state.
* Amounts use `decimal.Decimal`, so totals are exact (no float rounding).
* Input is parsed only with regex + `Decimal` / `strptime`; never `eval` or
  `exec`.
* `checks.py`: 30+ `assert` statements covering parsing (valid and invalid),
  totals against hand-calculated values, search and table output.

## Sample session

Full recording (10 expenses, including rejected bad input): `transcript.txt`.

```
Command (add, list, summary, search, quit): add
  Date (YYYY-MM-DD): 2025-13-01
  ! 2025-13-01 is not a real calendar date.
  Date (YYYY-MM-DD): 2025-01-03
  Amount: -5
  ! Amount must be greater than zero.
  Amount: abc
  ! Amount must be a number such as 12.50.
  Amount: 12.50
  ...

Command (add, list, summary, search, quit): list
 #  Date        Category       Amount  Note
--  ----------  -------------  ------  ----------------
 1  2025-01-03  food            12.50  Lunch with team
 2  2025-01-05  transport       45.00  Monthly bus pass
 3  2025-01-12  shopping        89.99  Running shoes
 4  2025-01-20  food            23.75  Groceries
 5  2025-02-02  entertainment   15.00  Movie tickets
 6  2025-02-07  food            60.25  Dinner out
 7  2025-02-14  entertainment   32.00  Board game night
 8  2025-02-20  transport       18.40  Taxi to airport
 9  2025-03-01  utilities      120.00  Electricity bill
10  2025-03-04  food             9.99  Coffee beans
--  ----------  -------------  ------  ----------------
                TOTAL          426.88

Command (add, list, summary, search, quit): summary
By category
  utilities      120.00
  food           106.49
  shopping        89.99
  transport       63.40
  entertainment   47.00

By month
  2025-01  171.24
  2025-03  129.99
  2025-02  125.65
```

### Hand check of the sample data

* food: 12.50 + 23.75 + 60.25 + 9.99 = 106.49
* Jan: 12.50 + 45.00 + 89.99 + 23.75 = 171.24
* Feb: 15.00 + 60.25 + 32.00 + 18.40 = 125.65
* Mar: 120.00 + 9.99 = 129.99
* Grand total: 426.88
