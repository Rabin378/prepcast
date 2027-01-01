# PrepCast

How many portions of one dish might a restaurant sell next week? PrepCast turns daily sales into seven daily estimates, compares two forecasting methods against unseen weeks, and writes a printable HTML report and a CSV.

**Python 3.10+ · Standard library only · Runs offline**

## Try it in a minute

From the project folder, run

```sh
python3 prepcast.py
open output/report.html
```

The second command is for macOS. On other systems, open the HTML file in your browser. Import `output/forecast.csv` into a spreadsheet to work with the estimates.

## Example result

[Inspect the sample input](data/demo.csv) · [View the seven-day forecast CSV](docs/example-forecast.csv)

The last input date is December 20, 2026. The first output row predicts 46 portions for December 21. The output column is named `predicted_portions` to distinguish estimates from recorded sales.

The bundled 168-day simulation forecasts **441 portions** for December 21–27, 2026. Saturday leads with 96. A kitchen manager could check Saturday staffing and reservations before setting a prep target.

| Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---:|---:|---:|---:|---:|---:|---:|
|46|51|51|52|67|96|78|

| Method | Validation MAE | Test MAE |
|---|---:|---:|
| Repeat last week | 7.14 | 6.36 |
| **Weekday average** | **5.00** | **4.54** |

Mean absolute error (MAE) measures how far each estimate falls from sales, in portions per day. Predicting 46 and selling 50 counts as an error of four. The selected method reduced test MAE by about 29% on this **synthetic** example. The simulation deliberately includes a strong weekly pattern. Real results will vary.

## Use your own daily sales

Keep customer data outside this repository. Supply a UTF-8 CSV for one dish at one location with at least 84 consecutive days, oldest first. The first lines should look like this.

```csv
date,portions
2026-01-01,42
2026-01-02,57
2026-01-03,80
```

Use whole numbers. Record zero for known zero sales. Investigate missing days before running the forecast. A missing record and a day with zero sales have different meanings.

```sh
python3 prepcast.py ../sales.csv --out ../weekly-plan
```

Each run replaces the two output files in the chosen folder. The forecast starts the day after the final observation.

## How the comparison works

1. Reserve the final 28 days for testing and the preceding 28 for model selection.
2. At the beginning of each validation week, predict seven days together. Repeat the previous week or average the four most recent observations for each weekday. Round averages to whole portions using Python's round-to-even rule.
3. Choose the method with lower validation MAE. Ties favor repeating last week.
4. Keep that choice fixed through the test period. Each new week can use actual sales from completed weeks. Both methods are scored for comparison.
5. Apply the selected method to the latest history for the next seven days.

The models use at most 28 days per forecast. Earlier rows beyond the last 84 days are validated but do not affect scores. Stockouts can hide unmet demand. Holidays, closures, promotions and waste costs are outside the model. Treat the output as a sales estimate and review upcoming events before ordering ingredients.

## Read and test the code

Start with [prepcast.py](prepcast.py) for the command-line flow. Follow [forecast.py](forecast.py) for validation, prediction and scoring, then [report.py](report.py) for presentation. [demo.py](demo.py) regenerates the fictional sales file with a fixed random seed.

```sh
python3 -m unittest discover -s tests -v
```

To experiment, add a function that takes 28 past counts and returns seven daily estimates. Register it in MODELS and test it on a fresh holdout period if you have already used the demo test results to guide your design.
