import json
from typing import Optional, Tuple
from core import db

def parse_expiry_years(exp: str) -> float:
    """Parse '1M','3M','6M','1Y','2Y' → years as float."""
    e = exp.strip().upper()
    if e.endswith("M"):
        return int(e[:-1]) / 12.0
    if e.endswith("Y"):
        return float(e[:-1])
    raise ValueError(f"Unsupported expiry format: {exp}")

def compute_event_premium(ccy: str, expiry: str, tenor: str, event_variance: float) -> Tuple[dict, Optional[str]]:
    """
    event_variance in nvol^2·years units (variance contribution of event window).
    Returns a dict ready for db.insert_basis_snapshot and an optional error message.
    """
    T = parse_expiry_years(expiry)
    sigma_imp = db.last_level(ccy, expiry, tenor, metric="atm")
    if sigma_imp is None:
        return {}, f"no ATM level for {ccy} {expiry}x{tenor}"

    var_imp = (sigma_imp ** 2) * T
    ev_var = max(0.0, float(event_variance))
    var_bg = var_imp - ev_var

    if var_bg <= 0:
        sigma_bg = 0.0
        quality = "invalid"
        basis_bp = sigma_imp  # treat as fully event-driven
    else:
        sigma_bg = (var_bg / T) ** 0.5
        quality = "ok"
        basis_bp = sigma_imp - sigma_bg

    std = db.rolling_basis_std(ccy, expiry, tenor, "event_premium", days=90)
    z = (basis_bp / std) if (std is not None and std > 0.5) else None

    inputs = {
        "expiry_years": T,
        "event_variance": ev_var,
        "var_imp": var_imp,
        "sigma_bg": sigma_bg
    }
    row = {
        "ts": db.now_iso(),
        "ccy": ccy,
        "expiry": expiry,
        "tenor": tenor,
        "basis_type": "event_premium",
        "swaption_vol": sigma_imp,
        "replicated_vol": sigma_bg,
        "basis_bp": basis_bp,
        "zscore": z,
        "inputs_json": json.dumps(inputs),
        "quality_flag": quality
    }
    return row, None

def compute_calendar_forward(ccy: str, short_expiry: str, long_expiry: str, tenor: str, realized_fwd: Optional[float]) -> Tuple[dict, Optional[str]]:
    """
    Forward vol between S and L (normal vols). If realized_fwd provided (nvol), basis = sigma_fwd - realized_fwd.
    Returns a dict ready for db.insert_basis_snapshot and an optional error.
    """
    S = parse_expiry_years(short_expiry)
    L = parse_expiry_years(long_expiry)
    if not (S < L):
        return {}, "short_expiry must be less than long_expiry"

    sigma_S = db.last_level(ccy, short_expiry, tenor, metric="atm")
    sigma_L = db.last_level(ccy, long_expiry, tenor, metric="atm")
    if sigma_S is None or sigma_L is None:
        return {}, f"missing ATM levels for {ccy} {short_expiry}x{tenor} or {long_expiry}x{tenor}"

    var_S = (sigma_S ** 2) * S
    var_L = (sigma_L ** 2) * L
    forward_var = (var_L - var_S) / (L - S)

    quality = "ok"
    if forward_var <= 0:
        sigma_fwd = 0.0
        quality = "invalid"
    else:
        sigma_fwd = forward_var ** 0.5

    if realized_fwd is not None:
        basis_bp = sigma_fwd - float(realized_fwd)
        std = db.rolling_basis_std(ccy, long_expiry, tenor, "calendar_forward", days=90)
        z = (basis_bp / std) if (std is not None and std > 0.5) else None
    else:
        basis_bp = 0.0
        z = None

    inputs = {
        "short_expiry": short_expiry,
        "long_expiry": long_expiry,
        "sigma_S": sigma_S,
        "sigma_L": sigma_L,
        "sigma_fwd": sigma_fwd,
        "realized_fwd": realized_fwd
    }

    row = {
        "ts": db.now_iso(),
        "ccy": ccy,
        "expiry": long_expiry,  # key calendar row on long expiry
        "tenor": tenor,
        "basis_type": "calendar_forward",
        "swaption_vol": sigma_L,
        "replicated_vol": sigma_fwd,
        "basis_bp": basis_bp,
        "zscore": z,
        "inputs_json": json.dumps(inputs),
        "quality_flag": quality
    }
    return row, None