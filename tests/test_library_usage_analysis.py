import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path

from library_usage_analysis import DataValidationError, analyze_rows, read_csv


class ReadCsvTests(unittest.TestCase):
    def read_text(self, text):
        temporary_file = tempfile.NamedTemporaryFile(
            mode="w", newline="", encoding="utf-8", delete=False
        )
        self.addCleanup(Path(temporary_file.name).unlink)
        with temporary_file:
            temporary_file.write(text)
        return read_csv(temporary_file.name)

    def test_reads_iso_dates_and_zero_counts(self):
        rows = self.read_text(
            "date,category,visits,loans\n2025-03-01,Adults,0,2\n"
        )
        self.assertEqual(
            rows,
            [{"date": date(2025, 3, 1), "category": "Adults", "visits": 0, "loans": 2}],
        )

    def test_reports_invalid_rows_with_line_numbers(self):
        with self.assertRaises(DataValidationError) as context:
            self.read_text(
                "date,category,visits,loans\n"
                "2025-02-30,Adults,1,2\n"
                "2025-03-01,Children,-1,3\n"
            )

        message = str(context.exception)
        self.assertIn("Row 2:", message)
        self.assertIn("date must be a valid YYYY-MM-DD date", message)
        self.assertIn("Row 3:", message)
        self.assertIn("visits must be a nonnegative whole number", message)

    def test_rejects_missing_required_header(self):
        with self.assertRaisesRegex(DataValidationError, "missing required column"):
            self.read_text("date,category,visits\n2025-03-01,Adults,1\n")


class AnalyzeRowsTests(unittest.TestCase):
    def test_totals_are_aggregated_and_busiest_day_ties_use_earliest_date(self):
        rows = [
            {"date": date(2025, 3, 2), "category": "Teens", "visits": 4, "loans": 2},
            {"date": date(2025, 3, 1), "category": "Adults", "visits": 3, "loans": 5},
            {"date": date(2025, 3, 2), "category": "Adults", "visits": 1, "loans": 3},
        ]

        summary = analyze_rows(rows)

        self.assertEqual(
            summary["daily_totals"],
            {
                date(2025, 3, 1): {"visits": 3, "loans": 5},
                date(2025, 3, 2): {"visits": 5, "loans": 5},
            },
        )
        self.assertEqual(
            summary["category_totals"],
            {
                "Teens": {"visits": 4, "loans": 2},
                "Adults": {"visits": 4, "loans": 8},
            },
        )
        self.assertEqual(summary["busiest_day"], date(2025, 3, 2))

    def test_empty_rows_have_no_busiest_day(self):
        self.assertIsNone(analyze_rows([])["busiest_day"])


if __name__ == "__main__":
    unittest.main()
