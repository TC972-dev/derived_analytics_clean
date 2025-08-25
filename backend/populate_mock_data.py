#!/usr/bin/env python3
"""
Script to populate the database with mock data for testing basis analysis
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.core import db
from backend.core.db import insert_metric

def populate_mock_data():
    """Populate database with mock volatility data"""
    
    # Mock ATM volatility data for different currencies, expiries, and tenors
    mock_data = [
        # EUR data
        ("EUR", "1M", "10Y", 50.0),
        ("EUR", "3M", "10Y", 47.0),
        ("EUR", "6M", "10Y", 44.0),
        ("EUR", "1Y", "10Y", 42.0),
        ("EUR", "1M", "5Y", 45.0),
        ("EUR", "3M", "5Y", 43.0),
        ("EUR", "6M", "5Y", 41.0),
        ("EUR", "1Y", "5Y", 39.0),
        
        # GBP data
        ("GBP", "1M", "10Y", 52.0),
        ("GBP", "3M", "10Y", 49.0),
        ("GBP", "6M", "10Y", 46.0),
        ("GBP", "1Y", "10Y", 44.0),
        ("GBP", "1M", "5Y", 47.0),
        ("GBP", "3M", "5Y", 45.0),
        ("GBP", "6M", "5Y", 43.0),
        ("GBP", "1Y", "5Y", 41.0),
        
        # USD data
        ("USD", "1M", "10Y", 48.0),
        ("USD", "3M", "10Y", 45.0),
        ("USD", "6M", "10Y", 42.0),
        ("USD", "1Y", "10Y", 40.0),
        ("USD", "1M", "5Y", 43.0),
        ("USD", "3M", "5Y", 41.0),
        ("USD", "6M", "5Y", 39.0),
        ("USD", "1Y", "5Y", 37.0),
    ]
    
    print("Populating database with mock volatility data...")
    
    for ccy, expiry, tenor, level in mock_data:
        try:
            insert_metric(
                ts=db.now_iso(),
                ccy=ccy,
                expiry=expiry,
                tenor=tenor,
                metric="atm",
                level=level
            )
            print(f"Added {ccy} {expiry}x{tenor} ATM: {level:.1f}")
        except Exception as e:
            print(f"Error adding {ccy} {expiry}x{tenor}: {e}")
    
    print("Database population complete!")

if __name__ == "__main__":
    populate_mock_data()
