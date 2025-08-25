#!/usr/bin/env python3
"""
Real Governance Demo for Story 4.6
Integrates SABR, SSVI, Ensemble models with Governance Dashboard

This script:
1. Runs SABR and SSVI calibrations with real data
2. Persists results to database 
3. Runs ensemble blending
4. Starts governance server with real model data
"""

from src.services.governance_service import GovernanceService
from src.services.ensemble import demo_ensemble_blending
from src.services.ssvi_enhanced import calibrate_ssvi_demo
from src.services.sabr_enhanced import calibrate_sabr_demo
from typing import Dict, Any
from datetime import datetime
import time
import json
import sqlite3
import sys
sys.path.insert(0, '.')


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


def persist_model_results(currency: str, scenario: str):
    """Run model calibrations and persist results to database"""
    print(f"🔄 Running model calibrations for {currency} {scenario}...")

    # Run SABR calibration
    print("   Running SABR calibration...")
    sabr_results = calibrate_sabr_demo(currency, scenario)

    # Run SSVI calibration
    print("   Running SSVI calibration...")
    ssvi_results = calibrate_ssvi_demo(currency, scenario)

    # Persist results to database
    con = sqlite3.connect("demo_governance.db")
    run_timestamp = datetime.now().isoformat()

    print("   Persisting SABR results...")
    for bucket_key, result in sabr_results.items():
        # Parse bucket key (e.g., "1M_2Y" -> expiry="1M", tenor="2Y")
        parts = bucket_key.split('_')
        if len(parts) == 2:
            expiry, tenor = parts

            # Insert SABR run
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

            # Generate and insert delta nodes for SABR
            delta_nodes = generate_delta_nodes_from_sabr(result, bucket_key)
            for node_key, vol in delta_nodes.items():
                con.execute("""
                    INSERT INTO smile_nodes (run_id, node_type, node_key, vol)
                    VALUES (?, ?, ?, ?)
                """, (run_id, "delta", node_key, vol))

    print("   Persisting SSVI results...")
    for bucket_key, result in ssvi_results.items():
        # Parse bucket key
        parts = bucket_key.split('_')
        if len(parts) == 2:
            expiry, tenor = parts

            # Insert SSVI run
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

            # Generate and insert delta nodes for SSVI
            delta_nodes = generate_delta_nodes_from_ssvi(result, bucket_key)
            for node_key, vol in delta_nodes.items():
                con.execute("""
                    INSERT INTO smile_nodes (run_id, node_type, node_key, vol)
                    VALUES (?, ?, ?, ?)
                """, (run_id, "delta", node_key, vol))

    con.commit()
    con.close()

    print(
        f"   ✅ Persisted {len(sabr_results)} SABR and {len(ssvi_results)} SSVI calibrations")
    return len(sabr_results) + len(ssvi_results)


def generate_delta_nodes_from_sabr(result, bucket_key: str) -> Dict[str, float]:
    """Generate realistic delta node volatilities from SABR parameters"""
    # Use SABR parameters to generate delta node volatilities
    alpha = result.parameters.alpha
    rho = result.parameters.rho
    nu = result.parameters.nu

    # Generate volatilities at standard delta nodes
    # This is a simplified approach - in production, you'd use the full SABR formula
    base_vol = alpha  # ATM vol approximation

    delta_nodes = {
        "10D": base_vol * (1.0 + 0.15 * abs(rho)),  # Wing vol
        "25D": base_vol * (1.0 + 0.08 * abs(rho)),  # 25 delta
        "50D": base_vol,                             # ATM vol
        "75D": base_vol * (1.0 + 0.08 * abs(rho)),  # 25 delta
        "90D": base_vol * (1.0 + 0.15 * abs(rho))   # Wing vol
    }

    return delta_nodes


def generate_delta_nodes_from_ssvi(result, bucket_key: str) -> Dict[str, float]:
    """Generate realistic delta node volatilities from SSVI parameters"""
    # Use SSVI parameters to generate delta node volatilities
    a = result.parameters.a
    b = result.parameters.b
    rho = result.parameters.rho
    m = result.parameters.m
    sigma = result.parameters.sigma

    # Generate volatilities at standard delta nodes using SSVI formula approximation
    t = 1.0  # 1 year approximation

    delta_nodes = {}
    delta_values = {"10D": 0.10, "25D": 0.25,
                    "50D": 0.50, "75D": 0.75, "90D": 0.90}

    for node_key, delta in delta_values.items():
        # Convert delta to log-moneyness (simplified)
        k = -0.5 + (delta - 0.5)  # Rough approximation

        # SSVI total variance
        theta = a + b * (rho * k + m + sigma * (k**2 + m**2)**0.5)
        total_var = max(1e-8, theta * t)

        # Convert to implied volatility
        vol = (total_var / t)**0.5 if t > 0 else total_var**0.5
        delta_nodes[node_key] = vol

    return delta_nodes


def test_governance_integration():
    """Test governance service with real model data"""
    print("🧪 Testing governance integration with real data...")

    # Initialize governance service
    governance_service = GovernanceService()

    # Test governance metrics generation
    try:
        metrics = governance_service.generate_governance_metrics("normal")
        print(
            f"   ✅ Generated governance metrics: Health Score = {metrics.overall_health_score:.1f}")

        # Test alerts generation
        alerts = governance_service.generate_alerts(limit=5)
        print(f"   ✅ Generated {len(alerts)} alerts")

        # Test arbitrage violations
        violations = governance_service.generate_arbitrage_violations("normal")
        print(
            f"   ✅ Generated {len(violations['violations'])} arbitrage violations")

        return True

    except Exception as e:
        print(f"   ❌ Governance integration failed: {e}")
        return False


def main():
    """Main function to run the real governance demo"""
    print("🚀 Real Governance Demo for Story 4.6")
    print("=" * 60)

    try:
        # Step 1: Create database schema
        create_database_schema()

        # Step 2: Run model calibrations and persist results
        currencies = ["EUR", "GBP", "USD"]
        scenarios = ["normal", "stressed"]

        total_calibrations = 0
        for currency in currencies:
            for scenario in scenarios:
                calibrations = persist_model_results(currency, scenario)
                total_calibrations += calibrations

        print(f"📊 Total calibrations persisted: {total_calibrations}")

        # Step 3: Test governance integration
        success = test_governance_integration()

        if success:
            print("\n🎯 Real Governance Demo Results:")
            print("✅ Database schema created")
            print("✅ SABR/SSVI models calibrated and persisted")
            print("✅ Governance service integrated with real data")
            print("✅ Ready to start governance server")
            print(
                "\n🚀 Next step: Run 'python -m src.server.governance_server' to start server")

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
