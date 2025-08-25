#!/usr/bin/env python3
"""
Database Schema Migration Script
Add missing columns for Story 4.1 mock data generation
"""

import sqlite3
import os

def migrate_database_schema():
    """Migrate database schema to support Story 4.1"""
    db_path = "demo_governance.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Database file not found: {db_path}")
        return False
    
    try:
        with sqlite3.connect(db_path) as con:
            print("🔄 Starting database schema migration for Story 4.1...")
            
            # Check if columns already exist
            existing_columns = []
            schema = con.execute("PRAGMA table_info(smile_run)").fetchall()
            for col in schema:
                existing_columns.append(col[1])
            
            # Add mock_data_flag column if missing
            if 'mock_data_flag' not in existing_columns:
                print("   ➕ Adding mock_data_flag column...")
                con.execute("""
                    ALTER TABLE smile_run 
                    ADD COLUMN mock_data_flag BOOLEAN DEFAULT FALSE
                """)
                print("   ✅ mock_data_flag column added")
            else:
                print("   ✅ mock_data_flag column already exists")
            
            # Add mock_data_version column if missing
            if 'mock_data_version' not in existing_columns:
                print("   ➕ Adding mock_data_version column...")
                con.execute("""
                    ALTER TABLE smile_run 
                    ADD COLUMN mock_data_version INTEGER DEFAULT 0
                """)
                print("   ✅ mock_data_version column added")
            else:
                print("   ✅ mock_data_version column already exists")
            
            # Create index for mock data if it doesn't exist
            try:
                print("   ➕ Creating mock data index...")
                con.execute("""
                    CREATE INDEX IF NOT EXISTS idx_smile_run_mock_data 
                    ON smile_run(mock_data_flag, mock_data_version)
                """)
                print("   ✅ Mock data index created")
            except Exception as e:
                print(f"   ⚠️ Index creation warning: {e}")
            
            # Commit changes
            con.commit()
            print("\n🎉 Database schema migration completed successfully!")
            
            # Verify the changes
            print("\n🔍 Verifying schema changes...")
            new_schema = con.execute("PRAGMA table_info(smile_run)").fetchall()
            for col in new_schema:
                if col[1] in ['mock_data_flag', 'mock_data_version']:
                    print(f"   ✅ {col[1]} ({col[2]}) - {'NOT NULL' if col[3] else 'NULLABLE'}")
            
            return True
            
    except Exception as e:
        print(f"❌ Database migration failed: {e}")
        return False

if __name__ == "__main__":
    success = migrate_database_schema()
    if success:
        print("\n🚀 Story 4.1 database schema is now ready!")
        print("   You can now run the mock data generator")
    else:
        print("\n❌ Migration failed - check error messages above")
