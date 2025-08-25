"""
Calendar No-Arb Backtest Tool (Story 2.12)

Usage:
    python -m backend.tools.calendar_backtest --start 2025-07-01 --end 2025-07-31 --ccy EUR --tenor 10Y --mode flag --output out.json

Process:
  * For each business day in range:
     - For each expiry gather the *latest* champion nodes with run_ts <= day_end_cutoff (16:00Z).
     - Run detection (no repair unless --mode=repair/shadow).
     - Record counts (violations, severe, violation_ratio).
  * Output JSON (and optional CSV) summary.

Limitations:
  - Assumes smile_run + smile_nodes contain historical champion runs.
  - Uses approximate year fraction from static mapping (extend as needed).
"""
from __future__ import annotations
import argparse, sqlite3, json, sys
from datetime import datetime, date, timedelta, timezone
from core.config import settings
from calendar.detect import detect_for_tenor
from typing import Optional

EXPIRY_TO_YF = {"1M": 1/12, "3M":0.25, "6M":0.5, "1Y":1.0, "2Y":2.0}

def yf(exp: str) -> float:
    return EXPIRY_TO_YF.get(exp, 0.25)

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--start", required=True, help="YYYY-MM-DD")
    p.add_argument("--end", required=True, help="YYYY-MM-DD")
    p.add_argument("--ccy", default="EUR")
    p.add_argument("--tenor", default="10Y")
    p.add_argument("--mode", choices=["flag","repair","shadow","off"], default="flag")
    p.add_argument("--output", help="JSON output file")
    p.add_argument("--csv", help="Optional CSV output path")
    return p.parse_args()

def daterange(d1: date, d2: date):
    cur = d1
    while cur <= d2:
        yield cur
        cur += timedelta(days=1)

def _conn():
    c = sqlite3.connect(settings.DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    return c

def latest_champion_run(ccy, expiry, tenor, cutoff_iso) -> Optional[int]:
    with _conn() as c:
        r = c.execute("""
          SELECT id FROM smile_run
           WHERE ccy=? AND expiry=? AND tenor=? AND champion=1 AND run_ts <= ?
           ORDER BY run_ts DESC LIMIT 1
        """,(ccy,expiry,tenor,cutoff_iso)).fetchone()
        return int(r["id"]) if r else None

def node_vol(run_id: int, node_key: str) -> Optional[float]:
    if run_id is None: return None
    with _conn() as c:
        r = c.execute("""
          SELECT vol FROM smile_nodes WHERE run_id=? AND node_key=?
        """,(run_id,node_key)).fetchone()
        return float(r["vol"]) if r else None

def main():
    args = parse_args()
    start_d = date.fromisoformat(args.start)
    end_d = date.fromisoformat(args.end)
    results = []
    expiries = settings.EXPIRIES
    node_keys = ["ATM","25P","25R","10P","10R"]

    # Local override of settings for mode (no adoption; detection only)
    from calendar.detect import Violation

    for d in daterange(start_d, end_d):
        if d.weekday() >= 5:  # skip weekends
            continue
        cutoff = datetime(d.year, d.month, d.day, 16, 0, 0, tzinfo=timezone.utc).isoformat()
        # Build fetch closure
        cache = {}
        def fetch(expiry: str, nk: str):
            key = (expiry,nk)
            if key in cache:
                return cache[key]
            rid = latest_champion_run(args.ccy, expiry, args.tenor, cutoff)
            if not rid:
                cache[key] = None
                return None
            vol = node_vol(rid, nk)
            if vol is None:
                cache[key] = None
                return None
            data = (vol, rid, yf(expiry))
            cache[key] = data
            return data
        # Run detection
        violations = detect_for_tenor(
            ccy=args.ccy,
            tenor=args.tenor,
            expiries=expiries,
            node_keys=node_keys,
            fetch_node_vol=fetch
        )
        total = len(violations)
        severe = sum(1 for v in violations if v.severity=="severe")
        n_exp = len(expiries)
        possible_pairs = (n_exp -1)* n_exp /2 * len(node_keys)
        ratio = (total/possible_pairs) if possible_pairs>0 else 0.0
        results.append({
            "date": d.isoformat(),
            "ccy": args.ccy,
            "tenor": args.tenor,
            "violations": total,
            "severe": severe,
            "violation_ratio": ratio
        })

    summary = {
        "parameters": {
            "start": start_d.isoformat(),
            "end": end_d.isoformat(),
            "ccy": args.ccy,
            "tenor": args.tenor,
            "mode": args.mode
        },
        "results": results
    }
    out_json = json.dumps(summary, indent=2)
    if args.output:
        with open(args.output,"w") as f:
            f.write(out_json)
    else:
        print(out_json)
    if args.csv:
        import csv
        with open(args.csv,"w",newline="") as f:
            w = csv.writer(f)
            w.writerow(["date","ccy","tenor","violations","severe","violation_ratio"])
            for r in results:
                w.writerow([r["date"], r["ccy"], r["tenor"], r["violations"], r["severe"], f'{r["violation_ratio"]:.6f}'])

if __name__ == "__main__":
    main()