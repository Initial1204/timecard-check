# Timecard Check

A local CSV checker for weekly shifts. It recalculates each day from the clock punches, catches inconsistent break entries and checks the weekly total before estimating gross pay. Python 3.9+ with no third-party packages.

## Try a week

Download this repository and run the following commands from its root.

```sh
python timecard.py examples/lunch.csv --rate 20
python timecard.py examples/night.csv
python timecard.py examples/midnight.csv
python -m unittest -v
```

The first example prints

```text
Paid: 39h 25m (39.42 hours)
Estimated gross: 788.33
```

To check your own card, enter a week in our [Live Pay Counter weekly time card](https://livepaycounter.com/time-clock-calculator/), choose **Download CSV**, then run `python timecard.py weekly-time-card.csv`. The rate is optional and stays out of the CSV. Command arguments can appear in shell history. Keep personal records out of public issues.

## What the checker accepts

Use the seven columns in [night.csv](examples/night.csv) or the nine columns in [midnight.csv](examples/midnight.csv). Use UTF-8, 24-hour HH:MM punches and English weekday names. Omit days off. Include a final Total row. A failed check exits with status 1 and reports the first issue. A successful check exits with status 0.

Each weekday can contain one shift under 24 hours, assigned to the starting day. Earlier end times cross midnight. A pair of lunch punches must fit inside the shift and agree with the unpaid minutes. For several breaks, omit both lunch punches and enter their combined unpaid minutes.

A weekly file has no dates or time zones. The checker uses wall-clock minutes. For shifts spanning a daylight saving transition, compare against dated timestamps before relying on the result. Pay assumes one flat rate before deductions, with no overtime premium.

See the [worked examples](examples/README.md) for rounding and midnight checks.
