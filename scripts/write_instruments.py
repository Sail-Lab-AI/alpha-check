"""Write the index membership file for a Qlib data folder built from
fetch_yahoo_daily.py output.

Usage:
    python write_instruments.py us <csv_dir> <qlib_dir>   -> instruments/sp500.txt
    python write_instruments.py jp <csv_dir> <qlib_dir>   -> instruments/n225.txt

us: one row per S&P 500 membership interval, clipped to the dates for which
    price data exists. Intervals with no price data are dropped.
jp: current Nikkei 225 constituents over their whole price history (the
    index's past changes are not applied).
"""
import csv
import sys
from pathlib import Path

region, csv_dir, qlib_dir = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
status = list(csv.DictReader(open(csv_dir.parent / f"{region}_fetch_status.csv")))
rows, kept, dropped = [], 0, 0
for r in status:
    f = csv_dir / f"{r['symbol']}.csv"
    if not f.exists():
        dropped += 1
        continue
    dates = [line.split(",")[1] for line in open(f).read().splitlines()[1:]]
    first, last = dates[0], dates[-1]
    hit = False
    for iv in r["membership"].split(";"):
        a, b = iv.split(":")
        start, end = max(a or first, first), min(b or last, last)
        if start <= end:
            rows.append((r["symbol"].upper(), start, end))
            hit = True
    kept += hit
    dropped += not hit
name = "sp500" if region == "us" else "n225"
out = qlib_dir / "instruments" / f"{name}.txt"
out.write_text("".join(f"{s}\t{a}\t{b}\n" for s, a, b in sorted(rows)))
print(f"{out}: {len(rows)} rows, {kept} symbols kept, {dropped} without usable data")
