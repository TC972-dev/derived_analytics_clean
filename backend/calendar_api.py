"""
Calendar Arbitrage API Endpoints
Provides API access to calendar arbitrage violations and repairs.

Implements CARB-08: API endpoint to list active violations & adjustments.
"""
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import sqlite3
import json
from core.config_extended import settings

app = FastAPI(title="Calendar Arbitrage API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/api/calendar/violations")
def get_calendar_violations(
    ccy: str = Query(..., description="Currency (EUR, GBP, USD)"),
    tenor: Optional[str] = Query(None, description="Tenor (optional)"),
    severity: Optional[str] = Query(None, description="Severity filter (info, warn, severe)"),
    active_only: bool = Query(True, description="Show only unrepaired severe/warn violations")
):
    """
    Get calendar arbitrage violations.
    
    Implements CARB-08: API endpoint to list active violations & adjustments.
    """
    if ccy not in settings.CURRENCIES:
        raise HTTPException(400, f"Invalid currency: {ccy}")
    
    con = sqlite3.connect(settings.DB_PATH)
    con.row_factory = sqlite3.Row
    
    try:
        # Build query
        query = """
            SELECT * FROM calendar_arb_flags 
            WHERE ccy = ?
        """
        params = [ccy]
        
        if tenor:
            query += " AND tenor = ?"
            params.append(tenor)
        
        if severity:
            query += " AND severity = ?"
            params.append(severity)
        
        if active_only:
            query += " AND repaired = 0 AND severity IN ('warn', 'severe')"
        
        query += " ORDER BY detected_ts DESC LIMIT 100"
        
        rows = con.execute(query, params).fetchall()
        
        violations = []
        for row in rows:
            violation = {
                "node": row["node_key"],
                "earlier_expiry": row["earlier_expiry"],
                "later_expiry": row["later_expiry"],
                "violation_tv": row["violation_tv"],
                "violation_pct": row["violation_pct"],
                "severity": row["severity"],
                "repaired": bool(row["repaired"]),
                "detected_ts": row["detected_ts"]
            }
            
            # Add repair information if available
            if row["repaired"] and row["repair_id"]:
                repair_row = con.execute("""
                    SELECT adjustment_vol_bp, method FROM calendar_arb_repair 
                    WHERE id = ?
                """, (row["repair_id"],)).fetchone()
                
                if repair_row:
                    violation["adjustment_vol_bp"] = repair_row["adjustment_vol_bp"]
                    violation["repair_method"] = repair_row["method"]
            
            violations.append(violation)
        
        return {
            "as_of": violations[0]["detected_ts"] if violations else None,
            "currency": ccy,
            "tenor": tenor,
            "violations": violations
        }
        
    finally:
        con.close()

@app.get("/api/calendar/repairs")
def get_calendar_repairs(
    ccy: str = Query(..., description="Currency (EUR, GBP, USD)"),
    tenor: Optional[str] = Query(None, description="Tenor (optional)"),
    limit: int = Query(100, description="Maximum number of repairs to return")
):
    """Get calendar arbitrage repairs."""
    if ccy not in settings.CURRENCIES:
        raise HTTPException(400, f"Invalid currency: {ccy}")
    
    con = sqlite3.connect(settings.DB_PATH)
    con.row_factory = sqlite3.Row
    
    try:
        query = """
            SELECT * FROM calendar_arb_repair 
            WHERE ccy = ?
        """
        params = [ccy]
        
        if tenor:
            query += " AND tenor = ?"
            params.append(tenor)
        
        query += " ORDER BY created_ts DESC LIMIT ?"
        params.append(limit)
        
        rows = con.execute(query, params).fetchall()
        
        repairs = []
        for row in rows:
            repair = {
                "ccy": row["ccy"],
                "tenor": row["tenor"],
                "node_key": row["node_key"],
                "expiry": row["expiry"],
                "raw_vol": row["raw_vol"],
                "repaired_vol": row["repaired_vol"],
                "adjustment_vol_bp": row["adjustment_vol_bp"],
                "adjustment_tv": row["adjustment_tv"],
                "method": row["method"],
                "created_ts": row["created_ts"]
            }
            
            # Parse factors JSON
            try:
                factors = json.loads(row["factors_json"])
                repair["factors"] = factors
            except:
                repair["factors"] = {}
            
            repairs.append(repair)
        
        return {
            "currency": ccy,
            "tenor": tenor,
            "repairs": repairs
        }
        
    finally:
        con.close()

@app.get("/api/calendar/summary")
def get_calendar_summary(
    ccy: Optional[str] = Query(None, description="Currency filter (optional)"),
    date: Optional[str] = Query(None, description="Date filter YYYY-MM-DD (optional)")
):
    """Get calendar arbitrage summary statistics."""
    con = sqlite3.connect(settings.DB_PATH)
    con.row_factory = sqlite3.Row
    
    try:
        query = """
            SELECT * FROM calendar_arb_summary 
            WHERE 1=1
        """
        params = []
        
        if ccy:
            query += " AND ccy = ?"
            params.append(ccy)
        
        if date:
            query += " AND date = ?"
            params.append(date)
        
        query += " ORDER BY date DESC, generated_ts DESC LIMIT 50"
        
        rows = con.execute(query, params).fetchall()
        
        summaries = []
        for row in rows:
            summary = {
                "date": row["date"],
                "ccy": row["ccy"],
                "tenor": row["tenor"],
                "nodes_checked": row["nodes_checked"],
                "violation_count": row["violation_count"],
                "severe_count": row["severe_count"],
                "avg_adjustment_vol_bp": row["avg_adjustment_vol_bp"],
                "max_adjustment_vol_bp": row["max_adjustment_vol_bp"],
                "generated_ts": row["generated_ts"]
            }
            summaries.append(summary)
        
        return {
            "summaries": summaries
        }
        
    finally:
        con.close()

@app.get("/api/calendar/health")
def calendar_health():
    """Health check for calendar arbitrage system."""
    con = sqlite3.connect(settings.DB_PATH)
    
    try:
        # Check if tables exist
        tables = ["calendar_arb_flags", "calendar_arb_repair", "calendar_arb_summary"]
        status = {}
        
        for table in tables:
            try:
                con.execute(f"SELECT COUNT(*) FROM {table}")
                status[table] = "ok"
            except:
                status[table] = "missing"
        
        # Check recent activity
        try:
            recent_violations = con.execute("""
                SELECT COUNT(*) FROM calendar_arb_flags 
                WHERE detected_ts >= datetime('now', '-1 hour')
            """).fetchone()[0]
            
            recent_repairs = con.execute("""
                SELECT COUNT(*) FROM calendar_arb_repair 
                WHERE created_ts >= datetime('now', '-1 hour')
            """).fetchone()[0]
            
            status["recent_activity"] = {
                "violations_last_hour": recent_violations,
                "repairs_last_hour": recent_repairs
            }
        except:
            status["recent_activity"] = "error"
        
        return {
            "status": "ok" if all(v == "ok" for v in status.values() if isinstance(v, str)) else "degraded",
            "tables": status
        }
        
    finally:
        con.close()
