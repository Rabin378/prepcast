"""Generate reproducible fictional daily sales for one restaurant dish."""
import csv
import random
from datetime import date, timedelta

rng = random.Random(378)
with open("data/demo.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["date", "portions"])
    for index in range(168):
        day = date(2026, 7, 6) + timedelta(days=index)
        typical = [38, 42, 45, 47, 64, 87, 72][day.weekday()]
        sales = typical + index // 21 + round(rng.gauss(0, 5))
        writer.writerow([day, sales])
