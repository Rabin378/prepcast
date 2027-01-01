"""Run the complete forecast from a CSV file."""
import argparse
import csv
from pathlib import Path

from forecast import evaluate, next_week, read_sales
from report import render


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, help="daily date,portions CSV")
    parser.add_argument("--out", type=Path, default=Path("output"))
    args = parser.parse_args()
    source = args.input or Path(__file__).parent / "data/demo.csv"
    report = args.out / "report.html"
    forecast = args.out / "forecast.csv"
    try:
        days, sales = read_sales(source)
        result = evaluate(sales)
        plan = next_week(days[-1], result.upcoming)
        args.out.mkdir(parents=True, exist_ok=True)
        for target in (forecast, report):
            if target.exists() and source.samefile(target):
                parser.error("Choose a different output directory to protect the input")
        report.write_text(render(days, result, args.input is None), encoding="utf-8")
        with forecast.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["date", "predicted_portions"])
            writer.writerows(plan)
    except (ValueError, OSError, OverflowError, csv.Error) as error:
        parser.error(str(error))
    print(f"{result.selected} | Test MAE {result.test[result.selected]:.2f} portions/day")
    print(report, forecast)


if __name__ == "__main__":
    main()
