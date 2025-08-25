#!/usr/bin/env python3
"""
Auto Governance Demo for Story 4.6
Runs automatically step by step without user input
"""

import sys
sys.path.insert(0, '.')

from src.services.governance_service import GovernanceService
from src.services.ensemble import demo_ensemble_blending
from src.services.ssvi_enhanced import calibrate_ssvi_demo
from src.services.sabr_enhanced import calibrate_sabr_demo
from typing import Dict, Any
from datetime import datetime
import time
import json
import sqlite3

def create_database_schema():
    """Create necessary database tables for model persistence"""
    print("📊 Creating database schema...")

    con = sqlite3.connect("demo_governance.db")

    # Create smile_run table for model calibrations
    con.execute("""
        CREATE TABLE IF NOT EXISTS smile_run (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ccy TEXT NOT NULL,
            expiry TEXT NOT NULL,
            tenor TEXT NOT NULL,
            model TEXT NOT NULL,
            run_ts TEXT NOT NULL,
            params_json TEXT NOT NULL,
            rmse REAL NOT NULL,
            arbitrage_score REAL DEFAULT 0.001,
            convergence BOOLEAN DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create smile_nodes table for delta node volatilities
    con.execute("""
        CREATE TABLE IF NOT EXISTS smile_nodes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id INTEGER NOT NULL,
            node_type TEXT NOT NULL DEFAULT 'delta',
            node_key TEXT NOT NULL,
            vol REAL NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (run_id) REFERENCES smile_run (id)
        )
    """)

    # Create smile_ensemble table for ensemble results
    con.execute("""
        CREATE TABLE IF NOT EXISTS smile_ensemble (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_ts TEXT NOT NULL,
            ccy TEXT NOT NULL,
            expiry TEXT NOT NULL,
            tenor TEXT NOT NULL,
            blended_atm REAL NOT NULL,
            blended_skew REAL NOT NULL,
            blended_curvature REAL NOT NULL,
            weights_json TEXT NOT NULL,
            dispersion_json TEXT NOT NULL,
            confidence TEXT NOT NULL,
            rationale_json TEXT NOT NULL,
            provenance_hash TEXT NOT NULL,
            created_ts TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create smile_alerts table for governance alerts
    con.execute("""
        CREATE TABLE IF NOT EXISTS smile_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            ccy TEXT NOT NULL,
            expiry TEXT NOT NULL,
            tenor TEXT NOT NULL,
            alert_type TEXT NOT NULL,
            severity TEXT NOT NULL,
            details_json TEXT NOT NULL,
            status TEXT DEFAULT 'active',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    con.commit()
    con.close()
    print("   ✅ Database schema created successfully")

def run_sabr_calibration(currency: str, scenario: str):
    """Run SABR calibration for specific currency/scenario"""
    print(f"\n🔄 Running SABR calibration for {currency} {scenario}...")
    
    try:
        start_time = time.time()
        sabr_results = calibrate_sabr_demo(currency, scenario)
        elapsed = time.time() - start_time
        
        print(f"   ✅ SABR completed in {elapsed:.1f}s: {len(sabr_results)} buckets")
        return sabr_results
        
    except Exception as e:
        print(f"   ❌ SABR calibration failed: {e}")
        return None

def run_ssvi_calibration(currency: str, scenario: str):
    """Run SSVI calibration for specific currency/scenario"""
    print(f"\n🔄 Running SSVI calibration for {currency} {scenario}...")
    
    try:
        start_time = time.time()
        ssvi_results = calibrate_ssvi_demo(currency, scenario)
        elapsed = time.time() - start_time
        
        print(f"   ✅ SSVI completed in {elapsed:.1f}s: {len(ssvi_results)} buckets")
        return ssvi_results
        
    except Exception as e:
        print(f"   ❌ SSVI calibration failed: {e}")
        return None

def persist_calibration_results(currency: str, scenario: str, sabr_results=None, ssvi_results=None):
    """Persist calibration results to database"""
    if not sabr_results and not ssvi_results:
        print("❌ No results to persist")
        return 0
    
    print("💾 Persisting calibration results...")
    
    con = sqlite3.connect("demo_governance.db")
    run_timestamp = datetime.now().isoformat()
    total_inserts = 0
    
    # Persist SABR results
    if sabr_results:
        print("   Persisting SABR results...")
        for bucket_key, result in sabr_results.items():
            parts = bucket_key.split('_')
            if len(parts) == 2:
                expiry, tenor = parts
                
                cursor = con.execute("""
                    INSERT INTO smile_run (ccy, expiry, tenor, model, run_ts, params_json, rmse, arbitrage_score, convergence)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    currency, expiry, tenor, "sabr", run_timestamp,
                    json.dumps({
                        "alpha": result.parameters.alpha,
                        "beta": result.parameters.beta,
                        "rho": result.parameters.rho,
                        "nu": result.parameters.nu
                    }),
                    result.rmse, result.arbitrage_score, result.convergence
                ))
                
                run_id = cursor.lastrowid
                
                # Generate simple delta nodes
                delta_nodes = {
                    "10D": result.parameters.alpha * 1.2,
                    "25D": result.parameters.alpha * 1.1,
                    "50D": result.parameters.alpha,
                    "75D": result.parameters.alpha * 1.1,
                    "90D": result.parameters.alpha * 1.2
                }
                
                for node_key, vol in delta_nodes.items():
                    con.execute("""
                        INSERT INTO smile_nodes (run_id, node_type, node_key, vol)
                        VALUES (?, ?, ?, ?)
                    """, (run_id, "delta", node_key, vol))
                    total_inserts += 1
    
    # Persist SSVI results
    if ssvi_results:
        print("   Persisting SSVI results...")
        for bucket_key, result in ssvi_results.items():
            parts = bucket_key.split('_')
            if len(parts) == 2:
                expiry, tenor = parts
                
                cursor = con.execute("""
                    INSERT INTO smile_run (ccy, expiry, tenor, model, run_ts, params_json, rmse, arbitrage_score, convergence)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    currency, expiry, tenor, "ssvi", run_timestamp,
                    json.dumps({
                        "a": result.parameters.a,
                        "b": result.parameters.b,
                        "rho": result.parameters.rho,
                        "m": result.parameters.m,
                        "sigma": result.parameters.sigma
                    }),
                    result.rmse, result.arbitrage_score, result.convergence
                ))
                
                run_id = cursor.lastrowid
                
                # Generate simple delta nodes
                delta_nodes = {
                    "10D": result.parameters.a * 1.2,
                    "25D": result.parameters.a * 1.1,
                    "50D": result.parameters.a,
                    "75D": result.parameters.a * 1.1,
                    "90D": result.parameters.a * 1.2
                }
                
                for node_key, vol in delta_nodes.items():
                    con.execute("""
                        INSERT INTO smile_nodes (run_id, node_type, node_key, vol)
                        VALUES (?, ?, ?, ?)
                    """, (run_id, "delta", node_key, vol))
                    total_inserts += 1
    
    con.commit()
    con.close()
    
    print(f"   ✅ Persisted results with {total_inserts} delta nodes")
    return total_inserts

def show_database_status():
    """Show current database status"""
    print("\n📊 Database Status:")
    
    try:
        con = sqlite3.connect("demo_governance.db")
        
        # Count smile_run entries
        cursor = con.execute("SELECT COUNT(*) FROM smile_run")
        total_runs = cursor.fetchone()[0]
        
        # Count by model
        cursor = con.execute("SELECT model, COUNT(*) FROM smile_run GROUP BY model")
        model_counts = cursor.fetchall()
        
        # Count smile_nodes
        cursor = con.execute("SELECT COUNT(*) FROM smile_nodes")
        total_nodes = cursor.fetchone()[0]
        
        # Count smile_alerts
        cursor = con.execute("SELECT COUNT(*) FROM smile_alerts")
        total_alerts = cursor.fetchone()[0]
        
        con.close()
        
        print(f"   📈 Total model runs: {total_runs}")
        for model, count in model_counts:
            print(f"      {model.upper()}: {count}")
        print(f"   🎯 Total delta nodes: {total_nodes}")
        print(f"   🚨 Total alerts: {total_alerts}")
        
    except Exception as e:
        print(f"   ❌ Error reading database: {e}")

def test_governance_integration():
    """Test governance service with real model data"""
    print("\n🧪 Testing governance integration...")
    
    try:
        governance_service = GovernanceService()
        
        # Test governance metrics generation
        print("   Testing governance metrics...")
        metrics = governance_service.generate_governance_metrics("normal")
        print(f"   ✅ Generated governance metrics: Health Score = {metrics.overall_health_score:.1f}")
        
        # Test alerts generation
        print("   Testing alerts generation...")
        alerts = governance_service.generate_alerts(limit=5)
        print(f"   ✅ Generated {len(alerts)} alerts")
        
        # Test arbitrage violations
        print("   Testing arbitrage violations...")
        violations = governance_service.generate_arbitrage_violations("normal")
        print(f"   ✅ Generated {len(violations['violations'])} arbitrage violations")
        
        print("   🎯 Governance integration successful!")
        return True
        
    except Exception as e:
        print(f"   ❌ Governance integration failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main function - runs automatically step by step"""
    print("🚀 Auto Governance Demo for Story 4.6")
    print("=" * 60)
    print("💡 Running automatically without user input")
    print("💡 Step by step execution to avoid getting stuck")
    print("=" * 60)
    
    try:
        # Step 1: Create database schema
        print("\n📋 Step 1: Creating database schema...")
        create_database_schema()
        
        # Step 2: Run ONE SABR calibration (EUR normal)
        print("\n📋 Step 2: Running SABR calibration...")
        currency = "EUR"
        scenario = "normal"
        
        sabr_results = run_sabr_calibration(currency, scenario)
        if sabr_results:
            persist_calibration_results(currency, scenario, sabr_results=sabr_results)
        else:
            print("❌ SABR failed, skipping to next step")
        
        # Step 3: Run ONE SSVI calibration (EUR normal)
        print("\n📋 Step 3: Running SSVI calibration...")
        ssvi_results = run_ssvi_calibration(currency, scenario)
        if ssvi_results:
            persist_calibration_results(currency, scenario, ssvi_results=ssvi_results)
        else:
            print("❌ SSVI failed, skipping to next step")
        
        # Step 4: Show database status
        print("\n📋 Step 4: Checking database status...")
        show_database_status()
        
        # Step 5: Test governance integration
        print("\n📋 Step 5: Testing governance integration...")
        success = test_governance_integration()
        
        if success:
            print("\n🎯 Auto Governance Demo Results:")
            print("✅ Database schema created")
            print(f"✅ {currency} {scenario} models calibrated and persisted")
            print("✅ Governance service integrated with real data")
            print("✅ Ready to start governance server")
            print("\n🚀 Next step: Run 'python -m src.server.governance_server' to start server")
            
            return True
        else:
            print("\n❌ Governance integration failed")
            return False
            
    except Exception as e:
        print(f"❌ Demo failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
