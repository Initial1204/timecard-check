"""Check a weekly time card CSV locally with Python 3.9+."""
import argparse
import csv
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
BASE = ["Day", "Clock in", "Clock out", "Ends next day", "Unpaid minutes",
        "Paid minutes", "Decimal hours"]
EXTENDED = BASE + ["Lunch out", "Back in"]


def clock(value):
    if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value):
        raise ValueError(f"expected HH:MM, got {value!r}")
    return 60 * int(value[:2]) + int(value[3:])


def hours(minutes):
    return (Decimal(minutes) / 60).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def verify_amounts(row, paid):
    expected = [str(paid), str(hours(paid))]
    if row[5:7] != expected:
        raise ValueError(f"expected {expected[0]} paid minutes and {expected[1]} decimal hours")


def shift(row):
    start, end = map(clock, row[1:3])
    length = (end - start) % 1440
    if not length:
        raise ValueError("equal punches are ambiguous")
    if row[3] != ("Yes" if end < start else "No"):
        raise ValueError("incorrect next-day flag")
    if not re.fullmatch(r"[0-9]{1,4}", row[4]) or int(row[4]) > length:
        raise ValueError("invalid unpaid minutes")
    unpaid = int(row[4])
    if any(row[7:]):
        out, back = map(clock, row[7:])
        offset = (out - start) % 1440
        pause = (back - out) % 1440
        if not pause or offset + pause > length or pause != unpaid:
            raise ValueError("lunch punches conflict with the shift or unpaid minutes")
    verify_amounts(row, length - unpaid)
    return length - unpaid


def audit(stream):
    rows = csv.reader(stream, strict=True)
    header = next(rows, None)
    if header not in (BASE, EXTENDED):
        raise ValueError("unrecognized weekly time card header")
    seen = set()
    total = 0
    finished = False
    for row in rows:
        try:
            if finished or len(row) != len(header):
                raise ValueError("unexpected row or wrong column count")
            day = row[0]
            if day == "Total":
                if not seen or any(row[1:5] + row[7:]):
                    raise ValueError("invalid total row")
                verify_amounts(row, total)
                finished = True
            else:
                if day not in DAYS or day in seen:
                    raise ValueError("unknown or duplicate weekday")
                total += shift(row)
                seen.add(day)
        except ValueError as exc:
            raise ValueError(f"line {rows.line_num}: {exc}") from exc
    if not finished:
        raise ValueError("missing Total row")
    return total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="weekly time card CSV")
    parser.add_argument("--rate", help="optional flat hourly rate, e.g. 20.50")
    args = parser.parse_args()
    if args.rate is not None and not re.fullmatch(r"[0-9]{1,8}(?:[.][0-9]{1,2})?", args.rate):
        parser.error("expected a non-negative hourly rate with up to two decimal places")
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as stream:
            total = audit(stream)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Check failed: {exc}", file=sys.stderr)
        return 1
    print(f"Paid: {total // 60}h {total % 60:02d}m ({hours(total)} hours)")
    if args.rate is not None:
        gross = (Decimal(args.rate) * total / 60).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        print(f"Estimated gross: {gross}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
