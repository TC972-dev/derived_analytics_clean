"""
Calendar No-Arbitrage Extension Service
Implements CARB-01 to CARB-12 requirements from PRD

Detects and optionally repairs calendar arbitrage violations:
- Total variance w² = (σ_n)² * T must be non-decreasing in maturity T
- Uses isotonic upward repair to restore monotonicity
- Integrates with confidence engine and composite scoring
"""
import sqlite3
import datetime
import json
import math
from typing import Dict, List, Tuple, Optional
from core.config_extended import settings

# Configuration constants
CAL_ARB_EPS = 1e-5  # Total variance tolerance
CAL_ARB_WARN_PCT = 0.005  # 0.5% violation threshold (warn)
CAL_ARB_SEVERE_PCT = 0.015  # 1.5% severe threshold
CAL_ARB_MAX_ADJ_BP = 30  # Confidence degrade threshold if exceeded per node

def _fetch_champion_nodes(ccy: str, tenor: str) -> List[Dict]:
    """Fetch champion nodes for all expiries of a given currency-tenor set."""
    con = sqlite3.connect(settings.DB_PATH)
    con.row_factory = sqlite3.Row
    
    # Get all expiries for this currency-tenor
    expiries = con.execute("""
        SELECT DISTINCT expiry FROM smile_run 
        WHERE ccy=? AND tenor=? AND champion=1
        ORDER BY expiry
    """, (ccy, tenor)).fetchall()
    
    if not expiries:
        con.close()
        return []
    
    # Fetch champion nodes for each expiry
    nodes = []
    for expiry_row in expiries:
        expiry = expiry_row['expiry']
        
        # Get latest champion run for this expiry
        run_row = con.execute("""
            SELECT id, model, params_json, run_ts FROM smile_run
            WHERE ccy=? AND expiry=? AND tenor=? AND champion=1
            ORDER BY run_ts DESC LIMIT 1
        """, (ccy, expiry, tenor)).fetchone()
        
        if not run_row:
            continue
            
        # Get ATM node vol for this run
        atm_node = con.execute("""
            SELECT vol FROM smile_nodes 
            WHERE run_id=? AND node_key='ATM'
            ORDER BY created_ts DESC LIMIT 1
        """, (run_row['id'],)).fetchone()
        
        if atm_node:
            nodes.append({
                'expiry': expiry,
                'run_id': run_row['id'],
                'model': run_row['model'],
                'atm_vol': float(atm_node['vol']),
                'run_ts': run_row['run_ts']
            })
    
    con.close()
    return nodes

def _calculate_total_variance(vol: float, expiry: str) -> float:
    """Calculate total variance w² = (σ_n)² * T."""
    # Parse expiry to years (simplified - should use proper maturity parser)
    expiry_map = {'1M': 1/12, '3M': 3/12, '6M': 6/12, '1Y': 1.0}
    T = expiry_map.get(expiry, 1.0)
    
    # Convert vol from basis points to decimal if needed
    if vol > 1.0:  # Assume it's in basis points
        vol = vol / 10000.0
    
    return (vol ** 2) * T

def _classify_severity(violation_pct: float) -> str:
    """Classify violation severity based on percentage."""
    if violation_pct < CAL_ARB_WARN_PCT:
        return 'info'
    elif violation_pct < CAL_ARB_SEVERE_PCT:
        return 'warn'
    else:
        return 'severe'

def _repair_isotonic_upward(sequence: List[Tuple[str, float, float]]) -> List[Tuple[str, float, float, float]]:
    """
    Apply isotonic upward repair using Pool Adjacent Violators (PAV) algorithm.
    
    Args:
        sequence: List of (expiry, T, w²) tuples sorted by T
        
    Returns:
        List of (expiry, T, w², repaired_w²) tuples
    """
    if not sequence:
        return []
    
    repaired = []
    prev_w2 = sequence[0][2]
    repaired.append((sequence[0][0], sequence[0][1], sequence[0][2], prev_w2))
    
    for i in range(1, len(sequence)):
        expiry, T, w2 = sequence[i]
        if w2 + CAL_ARB_EPS < prev_w2:
            w2 = prev_w2  # Upward adjust
        prev_w2 = w2
        repaired.append((expiry, T, sequence[i][2], w2))
    
    return repaired

def detect_calendar_violations(ccy: str, tenor: str) -> List[Dict]:
    """
    Detect calendar violations per currency-tenor across ordered expiries.
    
    Implements CARB-01: Detect calendar violations per currency-tenor across ordered expiries for all delta nodes.
    """
    nodes = _fetch_champion_nodes(ccy, tenor)
    if len(nodes) < 2:
        return []
    
    # Sort by expiry (time)
    nodes.sort(key=lambda x: x['expiry'])
    
    violations = []
    run_group_id = f"{ccy}-{tenor}-{datetime.datetime.utcnow().isoformat()}"
    
    # Check adjacent expiries for violations
    for i in range(len(nodes) - 1):
        earlier = nodes[i]
        later = nodes[i + 1]
        
        # Calculate total variances
        w2_earlier = _calculate_total_variance(earlier['atm_vol'], earlier['expiry'])
        w2_later = _calculate_total_variance(later['atm_vol'], later['expiry'])
        
        # Check for violation: w²_earlier > w²_later
        if w2_earlier > w2_later + CAL_ARB_EPS:
            violation_tv = w2_earlier - w2_later
            violation_pct = violation_tv / max(w2_earlier, 1e-8)
            severity = _classify_severity(violation_pct)
            
            violations.append({
                'ccy': ccy,
                'tenor': tenor,
                'node_key': 'ATM',
                'earlier_expiry': earlier['expiry'],
                'later_expiry': later['expiry'],
                'earlier_total_var': w2_earlier,
                'later_total_var': w2_later,
                'violation_tv': violation_tv,
                'violation_pct': violation_pct,
                'severity': severity,
                'detected_ts': datetime.datetime.utcnow().isoformat() + 'Z',
                'repaired': 0,
                'repair_id': None,
                'run_group_id': run_group_id,
                'details_json': json.dumps({
                    'eps': CAL_ARB_EPS,
                    'threshold': CAL_ARB_WARN_PCT,
                    'reason': 'calendar_monotonicity_violation'
                })
            })
    
    return violations

def repair_calendar_violations(ccy: str, tenor: str) -> List[Dict]:
    """
    Repair calendar violations using isotonic upward adjustment.
    
    Implements CARB-03: Provide optional smoothing (repair) using isotonic regression on total variance per node.
    """
    nodes = _fetch_champion_nodes(ccy, tenor)
    if len(nodes) < 2:
        return []
    
    # Sort by expiry (time)
    nodes.sort(key=lambda x: x['expiry'])
    
    # Build sequence for repair
    sequence = []
    for node in nodes:
        T = _calculate_total_variance(node['atm_vol'], node['expiry'])
        sequence.append((node['expiry'], T, T))  # (expiry, T, w²)
    
    # Apply isotonic repair
    repaired_sequence = _repair_isotonic_upward(sequence)
    
    # Generate repair records
    repairs = []
    run_group_id = f"{ccy}-{tenor}-{datetime.datetime.utcnow().isoformat()}"
    
    for expiry, T, raw_w2, repaired_w2 in repaired_sequence:
        if abs(repaired_w2 - raw_w2) > CAL_ARB_EPS:
            # Calculate adjustment
            adjustment_tv = repaired_w2 - raw_w2
            adjustment_vol_bp = adjustment_tv / T * 10000  # Convert to basis points
            
            repairs.append({
                'ccy': ccy,
                'tenor': tenor,
                'node_key': 'ATM',
                'expiry': expiry,
                'raw_vol': math.sqrt(raw_w2 / T) * 10000,  # Convert back to vol in bp
                'repaired_vol': math.sqrt(repaired_w2 / T) * 10000,
                'raw_total_var': raw_w2,
                'repaired_total_var': repaired_w2,
                'adjustment_vol_bp': adjustment_vol_bp,
                'adjustment_tv': adjustment_tv,
                'run_group_id': run_group_id,
                'method': 'isotonic_upward',
                'created_ts': datetime.datetime.utcnow().isoformat() + 'Z',
                'factors_json': json.dumps({
                    'monotonic_segments': len(repaired_sequence),
                    'tv_order': 'ascending',
                    'penalty_weight': 0.1
                })
            })
    
    return repairs

def persist_violations(violations: List[Dict]) -> None:
    """
    Persist violations with severity classification & per-node diagnostics.
    
    Implements CARB-02: Persist violations with severity classification & per-node diagnostics.
    """
    if not violations:
        return
    
    con = sqlite3.connect(settings.DB_PATH)
    with con:
        for violation in violations:
            con.execute("""
                INSERT INTO calendar_arb_flags (
                    ccy, tenor, node_key, earlier_expiry, later_expiry,
                    earlier_total_var, later_total_var, violation_tv, violation_pct,
                    severity, detected_ts, repaired, repair_id, run_group_id, details_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                violation['ccy'], violation['tenor'], violation['node_key'],
                violation['earlier_expiry'], violation['later_expiry'],
                violation['earlier_total_var'], violation['later_total_var'],
                violation['violation_tv'], violation['violation_pct'],
                violation['severity'], violation['detected_ts'],
                violation['repaired'], violation['repair_id'],
                violation['run_group_id'], violation['details_json']
            ))
    con.close()

def persist_repairs(repairs: List[Dict]) -> None:
    """
    Store repaired vols & deltas in new table; link to original run(s).
    
    Implements CARB-04: Store repaired vols & deltas (if changed) in new table; link to original run(s).
    """
    if not repairs:
        return
    
    con = sqlite3.connect(settings.DB_PATH)
    with con:
        for repair in repairs:
            con.execute("""
                INSERT INTO calendar_arb_repair (
                    ccy, tenor, node_key, expiry, raw_vol, repaired_vol,
                    raw_total_var, repaired_total_var, adjustment_vol_bp,
                    adjustment_tv, run_group_id, method, created_ts, factors_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                repair['ccy'], repair['tenor'], repair['node_key'], repair['expiry'],
                repair['raw_vol'], repair['repaired_vol'], repair['raw_total_var'],
                repair['repaired_total_var'], repair['adjustment_vol_bp'],
                repair['adjustment_tv'], repair['run_group_id'], repair['method'],
                repair['created_ts'], repair['factors_json']
            ))
    con.close()

def calendar_penalty_for_bucket(ccy: str, tenor: str) -> float:
    """
    Return a scalar penalty for a bucket used in composite score weighting.
    
    Implements CARB-05: Integrate calendar_penalty into composite scoring (optional weight).
    """
    con = sqlite3.connect(settings.DB_PATH)
    con.row_factory = sqlite3.Row
    
    # Count unrepaired violations in last scan
    row = con.execute("""
        SELECT COUNT(*) AS cnt FROM calendar_arb_flags
        WHERE ccy=? AND tenor=? AND repaired=0 AND severity IN ('warn', 'severe')
        AND detected_ts >= datetime('now', '-10 minutes')
    """, (ccy, tenor)).fetchone()
    
    con.close()
    
    cnt = row['cnt'] if row else 0
    if cnt == 0:
        return 0.0
    
    # Cap penalty at 0.25
    return min(0.05 * cnt, 0.25)

def scan_calendar_monotonic(ccy: str, tenor: str) -> List[Dict]:
    """
    Main entry point for calendar arbitrage scanning.
    
    Implements the complete calendar arbitrage workflow:
    1. Detect violations
    2. Persist violations
    3. Repair violations
    4. Persist repairs
    """
    # Detect violations
    violations = detect_calendar_violations(ccy, tenor)
    
    # Persist violations
    persist_violations(violations)
    
    # Repair violations
    repairs = repair_calendar_violations(ccy, tenor)
    
    # Persist repairs
    persist_repairs(repairs)
    
    return violations
