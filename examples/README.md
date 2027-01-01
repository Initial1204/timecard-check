# Three ways to check a weekly export

## Why five identical days can look short

In [lunch.csv](lunch.csv), each day runs from 08:30 to 17:00 with a break from 12:05 to 12:42. Subtracting 37 from 510 leaves 473 minutes. The displayed 7.88 hours has already been rounded.

| Calculation at 20 per hour | Hours | Gross estimate |
| --- | ---: | ---: |
| Add five rounded days | 39.40 | 788.00 |
| Round the hours after adding minutes | 39.42 | 788.40 |
| Multiply 2,365 minutes by 20 and divide by 60 | 39.4166… | 788.33 |

Use the last method for a flat rate. Check the display value by entering 39 hours and 25 minutes in our [decimal hours converter](https://livepaycounter.com/time-to-decimal-calculator/). The remaining time to 40 hours is 35 minutes.

## When a shift ends tomorrow

In [night.csv](night.csv), Friday starts at 22:00. Count two hours before midnight and six after, then deduct 45 minutes. Friday contributes 435 minutes. Monday contributes another 450, giving 14h 45m.

Make a copy, change the Friday flag from Yes to No and run the checker on the copy. It should report an incorrect next-day flag on line 3.

## When lunch crosses midnight too

In [midnight.csv](midnight.csv), the Wednesday break starts 105 minutes after clock-in and ends 135 minutes after clock-in. That makes a 30-minute break even though the second clock reading is smaller. Thursday has no unpaid time, so both lunch fields are empty. The two shifts add up to 810 paid minutes.

Try changing the first break to 06:00–06:30. Its duration still matches the deduction, but the break now lies outside the shift. The checker rejects the row.
