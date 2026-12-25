"""Download daily bars from Yahoo Finance and write one CSV per symbol,
ready for Qlib's dump_bin.

Usage:
    python fetch_yahoo_daily.py us  <out_dir>
    python fetch_yahoo_daily.py jp  <out_dir>

Output columns: symbol,date,open,high,low,close,volume,factor,vwap,amount

Conventions (same as the Qlib CN data used by AlphaPROBE):
  - open/high/low/close are adjusted for splits and dividends
    (raw price * factor, factor = adjclose / close).
  - volume is raw volume / factor.
  - Yahoo has no VWAP. vwap is approximated by (high + low + close) / 3 and
    amount by vwap * volume. Treat any factor that uses vwap with care.

Universe:
  - us: every ticker that was ever in the S&P 500 since 1996
        (github.com/fja05680/sp500, sp500_ticker_start_end.csv). Yahoo does
        not keep most delisted tickers, so those are missing (survivorship
        bias). A delisted ticker can also have been reused by another company.
  - jp: the current Nikkei 225 constituents only (official weight file from
        indexes.nikkei.co.jp). Past constituents are not included.
"""
import csv
import io
import json
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0"}
PAUSE = 0.6  # seconds between requests per worker; Yahoo answers 429 to bursts
START = int(datetime(2000, 1, 1, tzinfo=timezone.utc).timestamp())
END = int(time.time())
TODAY = datetime.now(timezone.utc).strftime("%Y-%m-%d")
SP500_URL = "https://raw.githubusercontent.com/fja05680/sp500/master/sp500_ticker_start_end.csv"
NK225_URL = "https://indexes.nikkei.co.jp/nkave/archives/file/nikkei_stock_average_weight_en.csv"


def get(url, tries=5):
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            last = e
            if e.code == 404:
                raise
            time.sleep(60 if e.code == 429 else 2 + 4 * i)
        except Exception as e:  # network errors
            last = e
            time.sleep(2 + 4 * i)
    raise last


def us_universe():
    rows = list(csv.DictReader(io.StringIO(get(SP500_URL).decode())))
    members = {}
    for r in rows:
        members.setdefault(r["ticker"], []).append((r["start_date"], r["end_date"]))
    # qlib symbol, yahoo symbol, membership intervals
    return [(t.replace(".", "_").replace("-", "_"), t.replace(".", "-"), iv) for t, iv in sorted(members.items())]


def jp_universe():
    raw = get(NK225_URL)
    for enc in ("utf-8-sig", "shift_jis", "cp932"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    out = []
    for row in csv.reader(io.StringIO(text)):
        if len(row) > 1 and len(row[1].strip()) == 4 and row[1].strip()[:3].isdigit():
            code = row[1].strip()
            out.append(("T" + code, code + ".T", [("", "")]))
    return out


def fetch(item, out_dir):
    sym, ysym, _ = item
    path = out_dir / f"{sym}.csv"
    if path.exists() and path.stat().st_size > 200:
        return sym, "cached"
    time.sleep(PAUSE)
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(ysym)}"
           f"?period1={START}&period2={END}&interval=1d&events=div%2Csplit")
    try:
        res = json.loads(get(url))["chart"]["result"]
    except urllib.error.HTTPError as e:
        return sym, f"http {e.code}"
    except Exception as e:
        return sym, f"error {type(e).__name__}"
    if not res or "timestamp" not in res[0]:
        return sym, "no data"
    d = res[0]
    q = d["indicators"]["quote"][0]
    adj = d["indicators"].get("adjclose", [{}])[0].get("adjclose")
    off = d["meta"].get("gmtoffset", 0)
    rows, seen = [], set()
    for i, ts in enumerate(d["timestamp"]):
        o, h, l, c, v = q["open"][i], q["high"][i], q["low"][i], q["close"][i], q["volume"][i]
        a = adj[i] if adj else c
        # v == 0: Yahoo fills exchange holidays with flat zero-volume rows
        if None in (o, h, l, c, v, a) or c <= 0 or a <= 0 or v <= 0:
            continue
        date = datetime.fromtimestamp(ts + off, tz=timezone.utc).strftime("%Y-%m-%d")
        if date >= TODAY:  # the current session may still be open
            continue
        if date in seen:
            continue
        seen.add(date)
        f = a / c
        ao, ah, al, ac = o * f, h * f, l * f, c * f
        vol = v / f
        vwap = (ah + al + ac) / 3
        rows.append((sym, date, ao, ah, al, ac, vol, f, vwap, vwap * vol))
    if len(rows) < 60:
        return sym, "too short"
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["symbol", "date", "open", "high", "low", "close", "volume", "factor", "vwap", "amount"])
        w.writerows(rows)
    return sym, f"ok {len(rows)} {rows[0][1]} {rows[-1][1]}"


def main():
    region, out_dir = sys.argv[1], Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    uni = us_universe() if region == "us" else jp_universe()
    print(f"{region}: {len(uni)} symbols", flush=True)
    status = {}
    with ThreadPoolExecutor(2) as ex:
        for n, (sym, st) in enumerate(ex.map(lambda it: fetch(it, out_dir), uni), 1):
            status[sym] = st
            if n % 100 == 0:
                print(n, flush=True)
    with open(out_dir.parent / f"{region}_fetch_status.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["symbol", "yahoo", "membership", "status"])
        for sym, ysym, iv in uni:
            w.writerow([sym, ysym, ";".join(f"{a}:{b}" for a, b in iv), status[sym]])
    ok = sum(s.startswith(("ok", "cached")) for s in status.values())
    print(f"done: {ok} of {len(uni)} with data", flush=True)


if __name__ == "__main__":
    main()
