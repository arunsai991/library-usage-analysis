# Library Usage Analysis

**GitHub Copilot-generated code for an AI-assisted learning project.** This
beginner-friendly project demonstrates CSV input, validation, aggregation, and
command-line output using only the Python 3 standard library.

## Dataset

`data/library_visits.csv` is a small, entirely invented dataset. Each row gives
one day's visit and loan counts for a library category. It contains no personal
data and does not describe a real library.

## What it calculates

- Daily visit and loan totals across categories.
- Visit and loan totals for each category across all dates.
- The busiest day, defined as the day with the most visits. If days tie, the
  earliest date is selected so the result is deterministic.

Dates must use the `YYYY-MM-DD` format and be valid calendar dates. Visit and
loan counts must be nonnegative whole numbers. Invalid rows are reported with
their CSV line numbers, and no partial summary is printed.

## Run

From the project directory, analyze the included sample:

```sh
python3 library_usage_analysis.py
```

Provide a different CSV file with the same `date,category,visits,loans` columns:

```sh
python3 library_usage_analysis.py path/to/library_visits.csv
```

The output for the included sample is in [`sample_output.txt`](sample_output.txt).

## Test

Run the unit tests with Python's built-in `unittest` module:

```sh
python3 -m unittest discover -s tests -v
```

## Limitations

The sample is deliberately small and synthetic; it is not representative
research or a forecast. The summary describes only the rows provided and does
not account for library size, opening hours, repeat visits, or other context.
There are no external APIs, dependencies, or network calls.
