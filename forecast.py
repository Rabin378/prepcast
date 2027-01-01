"""Compare weekly demand forecasts using only information available at each cutoff."""
import csv
from dataclasses import dataclass
from datetime import date, timedelta
from statistics import mean

WEEK = 7
HISTORY = 4 * WEEK
VALIDATION = 4 * WEEK
TEST = 4 * WEEK
MIN_DAYS = HISTORY + VALIDATION + TEST


def read_sales(path):
    """Require a complete daily series so that weekday offsets stay meaningful."""
    days, sales = [], []
    with open(path, encoding="utf-8-sig", newline="") as file:
        rows = csv.reader(file, strict=True)
        if next(rows, None) != ["date", "portions"]:
            raise ValueError("Expected header date,portions")
        for line, row in enumerate(rows, 2):
            if len(row) != 2:
                raise ValueError(f"Row {line} must have two fields")
            try:
                day = date.fromisoformat(row[0])
            except ValueError:
                raise ValueError(f"Invalid date at row {line}") from None
            if day.isoformat() != row[0]:
                raise ValueError(f"Use YYYY-MM-DD at row {line}")
            if days and (day - days[-1]).days != 1:
                raise ValueError(f"Expected consecutive dates at row {line}")
            if not row[1].isascii() or not row[1].isdigit():
                raise ValueError(f"Expected a nonnegative whole number at row {line}")
            days.append(day)
            sales.append(int(row[1]))
    if len(days) < MIN_DAYS:
        raise ValueError(f"Provide at least {MIN_DAYS} daily rows")
    return days, sales


def repeat_week(history):
    return history[-WEEK:]


def weekday_average(history):
    """For each upcoming day, average its last four weekday matches."""
    recent = history[-HISTORY:]
    return [round(mean(recent[i::WEEK])) for i in range(WEEK)]


MODELS = {"Last week": repeat_week, "Weekday average": weekday_average}


def backtest(model, sales, start, stop):
    predictions = []
    for cutoff in range(start, stop, WEEK):
        # Freeze all seven predictions before observing this week's sales.
        predictions.extend(model(sales[cutoff - HISTORY:cutoff]))
    return predictions


def mae(actual, predicted):
    return mean(abs(a - p) for a, p in zip(actual, predicted, strict=True))


@dataclass
class Result:
    selected: str
    validation: dict[str, float]
    test: dict[str, float]
    observed: list[int]
    predicted: list[int]
    upcoming: list[int]


def evaluate(sales):
    if len(sales) < MIN_DAYS:
        raise ValueError(f"Need at least {MIN_DAYS} days")
    split = len(sales) - TEST
    start = split - VALIDATION
    scores = {}
    for name, model in MODELS.items():
        estimates = backtest(model, sales, start, split)
        scores[name] = mae(sales[start:split], estimates)

    # Choose before looking at test outcomes. A tie keeps the simpler baseline.
    selected = min(scores, key=scores.get)
    observed = sales[split:]
    predictions = {name: backtest(model, sales, split, len(sales))
                   for name, model in MODELS.items()}
    test = {name: mae(observed, values) for name, values in predictions.items()}
    return Result(selected, scores, test, observed, predictions[selected],
                  MODELS[selected](sales))


def next_week(last_day, estimates):
    return [(last_day + timedelta(days=i), count)
            for i, count in enumerate(estimates, 1)]
