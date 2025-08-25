"""
Database helper functions for basis_snapshot table operations
"""

import sqlite3
import json
from typing import Dict, Any, Optional, List
from datetime import datetime
from .db import get_db_connection


def create_basis_snapshot(
    ccy: str,
    basis_type: str,
    swaption_vol: float,
    replicated_vol: float,
    basis_bp: float,
    zscore: float,
    inputs_json: Dict[str, Any],
    details_json: Optional[Dict[str, Any]] = None,
    quality_flag: str = "ok",
    window_days: int = 60
) -> int:
    """
    Insert a new basis snapshot record
    
    Args:
        ccy: Currency (EUR, USD, GBP)
        basis_type: Type of basis analysis (event_premium, calendar_forward, etc.)
        swaption_vol: Market swaption vol (nvol)
        replicated_vol: Model/replicated vol (nvol)
        basis_bp: Difference in basis points
        zscore: Z-score of the residual
        inputs_json: Calculation inputs as dict
        details_json: Additional details as dict (optional)
        quality_flag: Quality indicator (ok, warning, error, invalid)
        window_days: Rolling window for calculations
        
    Returns:
        ID of the inserted record
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO basis_snapshot (
                ccy, basis_type, swaption_vol, replicated_vol, basis_bp, zscore,
                inputs_json, details_json, quality_flag, window_days
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ccy, basis_type, swaption_vol, replicated_vol, basis_bp, zscore,
            json.dumps(inputs_json),
            json.dumps(details_json) if details_json else None,
            quality_flag, window_days
        ))
        
        record_id = cursor.lastrowid
        conn.commit()
        return record_id
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def get_basis_snapshots(
    ccy: Optional[str] = None,
    basis_type: Optional[str] = None,
    limit: int = 100,
    days_back: int = 30
) -> List[Dict[str, Any]]:
    """
    Retrieve basis snapshots with optional filtering
    
    Args:
        ccy: Filter by currency
        basis_type: Filter by basis type
        limit: Maximum number of records to return
        days_back: Number of days back to look
        
    Returns:
        List of basis snapshot records
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        query = """
            SELECT * FROM basis_snapshot 
            WHERE timestamp >= datetime('now', '-{} days')
        """.format(days_back)
        
        params = []
        if ccy:
            query += " AND ccy = ?"
            params.append(ccy)
        if basis_type:
            query += " AND basis_type = ?"
            params.append(basis_type)
            
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        columns = [description[0] for description in cursor.description]
        
        results = []
        for row in cursor.fetchall():
            record = dict(zip(columns, row))
            # Parse JSON fields
            if record.get('inputs_json'):
                record['inputs_json'] = json.loads(record['inputs_json'])
            if record.get('details_json'):
                record['details_json'] = json.loads(record['details_json'])
            results.append(record)
            
        return results
        
    finally:
        conn.close()


def calculate_rolling_residual_std(
    ccy: str,
    basis_type: str,
    window_days: int = 60
) -> float:
    """
    Calculate rolling standard deviation of residuals for z-score computation
    
    Args:
        ccy: Currency
        basis_type: Basis type
        window_days: Rolling window size
        
    Returns:
        Standard deviation of residuals over the window
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT basis_bp FROM basis_snapshot 
            WHERE ccy = ? AND basis_type = ? 
            AND timestamp >= datetime('now', '-{} days')
            ORDER BY timestamp DESC
        """.format(window_days), (ccy, basis_type))
        
        residuals = [row[0] for row in cursor.fetchall()]
        
        if len(residuals) < 2:
            return 1.0  # Default value if insufficient data
            
        # Calculate standard deviation
        mean = sum(residuals) / len(residuals)
        variance = sum((x - mean) ** 2 for x in residuals) / (len(residuals) - 1)
        return variance ** 0.5
        
    finally:
        conn.close()


def get_basis_summary_by_type() -> List[Dict[str, Any]]:
    """
    Get summary statistics by basis type and currency
    
    Returns:
        List of summary records
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT * FROM v_basis_summary_by_type
            ORDER BY basis_type, ccy
        """)
        
        columns = [description[0] for description in cursor.description]
        results = []
        
        for row in cursor.fetchall():
            record = dict(zip(columns, row))
            results.append(record)
            
        return results
        
    finally:
        conn.close()


def get_recent_basis_snapshots(limit: int = 50) -> List[Dict[str, Any]]:
    """
    Get recent basis snapshots for dashboard display
    
    Args:
        limit: Maximum number of records to return
        
    Returns:
        List of recent basis snapshots
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT * FROM v_recent_basis_snapshots
            LIMIT ?
        """, (limit,))
        
        columns = [description[0] for description in cursor.description]
        results = []
        
        for row in cursor.fetchall():
            record = dict(zip(columns, row))
            results.append(record)
            
        return results
        
    finally:
        conn.close()


def validate_basis_calculation(
    basis_type: str,
    inputs: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Validate basis calculation inputs and determine quality flag
    
    Args:
        basis_type: Type of basis calculation
        inputs: Calculation inputs
        
    Returns:
        Validation result with quality flag and any warnings
    """
    quality_flag = "ok"
    warnings = []
    
    if basis_type == "event_premium":
        # Check if event variance exceeds implied variance
        sigma_implied = inputs.get('sigma_implied', 0)
        time_horizon = inputs.get('time_horizon', 0)
        event_variance = inputs.get('event_variance', 0)
        
        implied_variance = sigma_implied ** 2 * time_horizon
        if event_variance >= implied_variance:
            quality_flag = "invalid"
            warnings.append("Event variance exceeds or equals implied variance")
            
    elif basis_type == "calendar_forward":
        # Check if forward variance is valid
        sigma_short = inputs.get('sigma_short', 0)
        sigma_long = inputs.get('sigma_long', 0)
        expiry_short = inputs.get('expiry_short', 0)
        expiry_long = inputs.get('expiry_long', 0)
        
        if expiry_short >= expiry_long:
            quality_flag = "invalid"
            warnings.append("Short expiry must be less than long expiry")
            
        short_variance = sigma_short ** 2 * expiry_short
        long_variance = sigma_long ** 2 * expiry_long
        
        if long_variance < short_variance:
            quality_flag = "invalid"
            warnings.append("Forward variance would be negative")
            
    return {
        "quality_flag": quality_flag,
        "warnings": warnings,
        "is_valid": quality_flag != "invalid"
    }
