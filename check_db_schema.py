#!/usr/bin/env python3
"""
Database Schema Checker
Check current database schema to identify missing columns for Story 4.1
"""

import sqlite3
import os

def check_database_schema():
    """Check current database schema"""
    db_path = "demo_governance.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Database file not found: {db_path}")
        return
    
    try:
        with sqlite3.connect(db_path) as con:
            # Check if tables exist
            tables = con.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' 
                ORDER BY name
            """).fetchall()
            
            print("📊 Current Database Tables:")
            for table in tables:
                print(f"   - {table[0]}")
            
            # Check smile_run table schema
            if any('smile_run' in table for table in tables):
                print("\n🔍 smile_run Table Schema:")
                schema = con.execute("PRAGMA table_info(smile_run)").fetchall()
                for col in schema:
                    print(f"   - {col[1]} ({col[2]}) - {'NOT NULL' if col[3] else 'NULLABLE'}")
                
                # Check for missing columns needed by Story 4.1
                existing_columns = [col[1] for col in schema]
                required_columns = ['mock_data_flag', 'mock_data_version']
                missing_columns = [col for col in required_columns if col not in existing_columns]
                
                if missing_columns:
                    print(f"\n❌ Missing columns for Story 4.1: {missing_columns}")
                    print("   These columns need to be added to support mock data generation")
                else:
                    print("\n✅ All required columns present for Story 4.1")
                    
            else:
                print("\n❌ smile_run table not found")
                
    except Exception as e:
        print(f"❌ Error checking database: {e}")

if __name__ == "__main__":
    check_database_schema()
