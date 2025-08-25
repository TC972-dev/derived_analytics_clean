"""
Utility functions to parse expiry / tenor strings into year fractions (ACT/365 simple).
Supported formats:
- Weeks: 1W,2W
- Months: 1M,2M,3M,6M,9M,18M
- Years: 1Y,2Y,3Y,5Y,7Y,10Y,12Y,15Y,20Y,30Y
- Forward start like 1x2, 2x3 (return start, end in years) for future extension.
"""
from __future__ import annotations
import re

ACT365 = 365.0

def parse_expiry_to_years(expiry: str) -> float:
    expiry = expiry.strip().upper()
    m = re.fullmatch(r"(\d+)([WMY])", expiry)
    if not m:
        raise ValueError(f"Unrecognized expiry format: {expiry}")
    n, unit = int(m.group(1)), m.group(2)
    if unit == "W":
        return n * 7 / ACT365
    if unit == "M":
        return n * 30.4375 / ACT365  # average month
    if unit == "Y":
        return float(n)
    raise ValueError(expiry)

def parse_tenor_to_years(tenor: str) -> float:
    return parse_expiry_to_years(tenor)

def parse_forward_start(forward: str) -> tuple[float,float]:
    # e.g. 1x2, 2x3, 5x7, 5x10 etc (numbers are years)
    m = re.fullmatch(r"(\d+)x(\d+)", forward.lower())
    if not m:
        raise ValueError(f"Unrecognized forward format: {forward}")
    start = float(m.group(1))
    end = float(m.group(2))
    if end <= start:
        raise ValueError("End must exceed start")
    return start, end