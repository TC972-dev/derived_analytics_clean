#!/usr/bin/env python3
"""
Check smile_nodes table schema
Identify what columns exist and what's missing
"""

import sqlite3

def check_smile_nodes_schema():
    """Check smile_nodes table schema"""
    try:
        with sqlite3.connect("demo_governance.db") as con:
            print("🔍 Checking smile_nodes table schema...")
            
            # Get table schema
            schema = con.execute("PRAGMA table_info(smile_nodes)").fetchall()
            
            print("📊 smile_nodes Table Schema:")
            for col in schema:
                print(f"   - {col[1]} ({col[2]}) - {'NOT NULL' if col[3] else 'NULLABLE'}")
            
            # Check for required columns
            existing_columns = [col[1] for col in schema]
            required_columns = ['id', 'run_id', 'node_key', 'vol']
            optional_columns = ['bid', 'ask']
            
            print(f"\n✅ Required columns present: {[col for col in required_columns if col in existing_columns]}")
            print(f"❌ Required columns missing: {[col for col in required_columns if col not in existing_columns]}")
            print(f"📋 Optional columns present: {[col for col in optional_columns if col in existing_columns]}")
            print(f"📋 Optional columns missing: {[col for col in optional_columns if col not in existing_columns]}")
            
            return existing_columns
            
    except Exception as e:
        print(f"❌ Error checking schema: {e}")
        return []

if __name__ == "__main__":
    check_smile_nodes_schema()
