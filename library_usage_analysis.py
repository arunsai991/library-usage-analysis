"""Analyze synthetic library visits and loans using only the Python standard library."""

import argparse
import csv
from datetime import date
from pathlib import Path


DEFAULT_CSV = Path(__file__).parent / "data" / "library_visits.csv"
REQUIRED_COLUMNS = ("date", "category", "visits", "loans")


class DataValidationError(Exception):
    """Raised when a CSV file contains rows that cannot be analyzed."""


def read_csv(path):
    """Read and validate a CSV file, returning one dictionary per valid row."""
    rows = []
    errors = []

    with open(path, newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        headers = reader.fieldnames
        if headers is None:
            raise DataValidationError("CSV file is empty; expected a header row.")

        missing_columns = [column for column in REQUIRED_COLUMNS if column not in headers]
        if missing_columns:
            raise DataValidationError(
                "CSV header is missing required column(s): "
                + ", ".join(missing_columns)
                + "."
            )
        if len(headers) != len(set(headers)):
            raise DataValidationError("CSV header contains duplicate column names.")

        for line_number, record in enumerate(reader, start=2):
            if all(value is None for value in record.values()):
                continue

            row_errors = []
            if None in record:
                row_errors.append("has more values than the header")
            if any(record.get(column) is None for column in REQUIRED_COLUMNS):
                row_errors.append("is missing one or more values")

            parsed_date = None
            date_text = (record.get("date") or "").strip()
            try:
                parsed_date = date.fromisoformat(date_text)
                if parsed_date.isoformat() != date_text:
                    raise ValueError
            except ValueError:
                row_errors.append("date must be a valid YYYY-MM-DD date")

            category = (record.get("category") or "").strip()
            if not category:
                row_errors.append("category must not be blank")

            counts = {}
            for column in ("visits", "loans"):
                value = (record.get(column) or "").strip()
                try:
                    count = int(value)
                    if count < 0:
                        raise ValueError
                    counts[column] = count
                except ValueError:
                    row_errors.append(f"{column} must be a nonnegative whole number")

            if row_errors:
                errors.append(f"Row {line_number}: " + "; ".join(row_errors) + ".")
                continue

            rows.append(
                {
                    "date": parsed_date,
                    "category": category,
                    "visits": counts["visits"],
                    "loans": counts["loans"],
                }
            )

    if errors:
        raise DataValidationError("\n".join(errors))
    return rows


def analyze_rows(rows):
    """Return daily and category totals and the busiest day by visits."""
    daily_totals = {}
    category_totals = {}

    for row in rows:
        day = row["date"]
        category = row["category"]
        daily = daily_totals.setdefault(day, {"visits": 0, "loans": 0})
        category_total = category_totals.setdefault(
            category, {"visits": 0, "loans": 0}
        )
        for measure in ("visits", "loans"):
            daily[measure] += row[measure]
            category_total[measure] += row[measure]

    busiest_day = None
    if daily_totals:
        busiest_day = min(
            daily_totals,
            key=lambda day: (-daily_totals[day]["visits"], day),
        )

    return {
        "daily_totals": daily_totals,
        "category_totals": category_totals,
        "busiest_day": busiest_day,
    }


def format_summary(summary):
    """Format an analysis summary as deterministic plain text."""
    lines = [
        "Library usage summary",
        "",
        "Daily totals:",
        "Date        Visits  Loans",
    ]
    for day in sorted(summary["daily_totals"]):
        totals = summary["daily_totals"][day]
        lines.append(f"{day.isoformat()}  {totals['visits']:>6}  {totals['loans']:>5}")

    lines.extend(["", "Category totals:", "Category    Visits  Loans"])
    for category in sorted(summary["category_totals"]):
        totals = summary["category_totals"][category]
        lines.append(f"{category:<11} {totals['visits']:>6}  {totals['loans']:>5}")

    busiest_day = summary["busiest_day"]
    if busiest_day is None:
        lines.extend(["", "Busiest day (by visits): N/A (no data)"])
    else:
        visits = summary["daily_totals"][busiest_day]["visits"]
        lines.extend(
            [
                "",
                f"Busiest day (by visits): {busiest_day.isoformat()} ({visits} visits)",
            ]
        )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Summarize daily library visits and loans from a CSV file."
    )
    parser.add_argument(
        "csv_path",
        nargs="?",
        type=Path,
        default=DEFAULT_CSV,
        help=f"CSV file to analyze (default: {DEFAULT_CSV})",
    )
    args = parser.parse_args()

    try:
        rows = read_csv(args.csv_path)
    except (OSError, UnicodeError, csv.Error, DataValidationError) as error:
        parser.exit(2, f"Error: {error}\n")

    print(format_summary(analyze_rows(rows)))


if __name__ == "__main__":
    main()
