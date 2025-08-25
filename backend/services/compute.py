from datetime import datetime, timezone
from typing import Dict, Any, List
from core import db

def build_snapshot(metric: str, ccy: str) -> Dict[str, Any]:
    """
    Build a richness snapshot for the given metric and currency
    """
    # Mock data for now - in production this would come from real market data
    expiries = ["1M", "3M", "6M", "1Y"]
    tenors = ["2Y", "5Y", "10Y", "30Y"]
    
    cells = []
    for expiry in expiries:
        for tenor in tenors:
            # Generate mock z-scores
            import random
            z_score = random.uniform(-2.5, 2.5)
            level = abs(z_score)
            change_dod = random.uniform(-0.5, 0.5)
            
            cell = {
                "expiry": expiry,
                "tenor": tenor,
                "value": z_score,
                "level": level,
                "change_dod": change_dod,
                "confidence": "high" if level < 1.5 else "medium" if level < 2.0 else "low",
                "stale": False,
                "why": None,
                "sources": random.randint(3, 8),
                "last_update": datetime.now(timezone.utc).isoformat()
            }
            cells.append(cell)
    
    return {
        "as_of": datetime.now(timezone.utc).isoformat(),
        "currency": ccy,
        "metric": metric,
        "unit": "zscore",
        "expiries": expiries,
        "tenors": tenors,
        "cells": cells,
        "stats": {
            "total_cells": len(cells),
            "high_confidence": len([c for c in cells if c["confidence"] == "high"]),
            "medium_confidence": len([c for c in cells if c["confidence"] == "medium"]),
            "low_confidence": len([c for c in cells if c["confidence"] == "low"])
        }
    }
