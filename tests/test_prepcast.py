import csv
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

from forecast import backtest, evaluate, next_week, read_sales, repeat_week, weekday_average
from report import render

ROOT = Path(__file__).resolve().parents[1]


class ForecastTests(unittest.TestCase):
    def test_weekday_alignment(self):
        self.assertEqual(weekday_average(list(range(28))), [10, 12, 12, 14, 14, 16, 16])

    def test_perfect_weekly_pattern_and_tie(self):
        result = evaluate(list(range(7)) * 12)
        self.assertEqual(result.selected, "Last week")
        self.assertEqual(result.test[result.selected], 0)
        self.assertEqual(result.upcoming, list(range(7)))

    def test_no_within_week_leakage(self):
        sales = [1] * 28 + [100] * 14
        self.assertEqual(backtest(repeat_week, sales, 28, 42), [1] * 7 + [100] * 7)

    def test_test_period_does_not_choose_model(self):
        history = [10] * 56
        result = evaluate(history + [0, 100] * 14)
        self.assertLess(result.test["Weekday average"], result.test["Last week"])
        self.assertEqual(result.selected, "Last week")

    def test_year_boundary(self):
        plan = next_week(date(2026, 12, 30), [1] * 7)
        self.assertEqual(plan[-1], (date(2027, 1, 6), 1))

    def test_zero_sales(self):
        days, _ = read_sales(ROOT / "data/demo.csv")
        self.assertIn("0 portions forecast", render(days, evaluate([0] * len(days))))

    def test_invalid_input(self):
        cases = [("day,count", "header"), ("date,portions", "84"),
                 ("date,portions\n2026-02-29,3", "Invalid date"),
                 ("date,portions\n2026-01-01,-2", "nonnegative"),
                 ("date,portions\n2026-01-01,1.2", "nonnegative"),
                 ("date,portions\n2026-01-01,1\n2026-01-01,2", "consecutive"),
                 ("date,portions\n2026-01-01,1\n2026-01-03,2", "consecutive")]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sales.csv"
            for content, message in cases:
                with self.subTest(content=content):
                    path.write_text(content)
                    with self.assertRaisesRegex(ValueError, message):
                        read_sales(path)

    def test_demo_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run([sys.executable, ROOT / "prepcast.py"], cwd=folder,
                           check=True, capture_output=True)
            output = Path(folder) / "output"
            with (output / "forecast.csv").open() as file:
                rows = list(csv.reader(file))
            self.assertEqual(len(rows), 8)
            self.assertEqual(rows[6], ["2026-12-26", "96"])
            self.assertIn("441 portions forecast", (output / "report.html").read_text(encoding="utf-8"))

    def test_custom_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            sales = root / "sales.csv"
            days, _ = read_sales(ROOT / "data/demo.csv")
            sales.write_text("date,portions\n" + "".join(f"{day},12\n" for day in days),
                             encoding="utf-8-sig")
            subprocess.run([sys.executable, ROOT / "prepcast.py", sales, "--out", root],
                           check=True, capture_output=True)
            html = (root / "report.html").read_text(encoding="utf-8")
            self.assertIn("84 portions forecast", html)
            self.assertNotIn("Synthetic demo", html)

    def test_protect_input_from_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            original = (ROOT / "data/demo.csv").read_bytes()
            for filename in ("forecast.csv", "report.html"):
                with self.subTest(filename=filename):
                    source = root / filename
                    source.write_bytes(original)
                    run = subprocess.run([sys.executable, ROOT / "prepcast.py", source,
                                          "--out", root], capture_output=True)
                    self.assertEqual(run.returncode, 2)
                    self.assertIn(b"protect the input", run.stderr)
                    self.assertEqual(source.read_bytes(), original)
