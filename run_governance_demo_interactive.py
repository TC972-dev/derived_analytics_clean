#!/usr/bin/env python3
"""
Interactive Governance Demo for Story 4.6
User chooses which calibrations to run step by step
"""

import sqlite3
import json
import time
from datetime import datetime
from typing import Dict, Any
from src.services.sabr_enhanced import calibrate_sabr_demo
from src.services.ssvi_enhanced import calibrate_ssvi_demo
from src.services.ensemble import demo_ensemble_blending
from src.services.governance_service import GovernanceService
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


def show_menu():
    """Show the interactive menu"""
    print("\n" + "="*60)
    print("🎯 INTERACTIVE GOVERNANCE DEMO MENU")
    print("="*60)
    print("1. Run SABR calibration (choose currency/scenario)")
    print("2. Run SSVI calibration (choose currency/scenario)")
    print("3. Run both SABR + SSVI for a currency/scenario")
    print("4. Show current database status")
    print("5. Test governance integration")
    print("6. Start governance server")
    print("7. Exit")
    print("="*60)


def get_user_choice():
    """Get user choice for currency and scenario"""
    currencies = ["EUR", "GBP", "USD"]
    scenarios = ["normal", "stressed"]

    print("\n📊 Available options:")
    print(f"   Currencies: {', '.join(currencies)}")
    print(f"   Scenarios: {', '.join(scenarios)}")

    while True:
        try:
            currency = input(
                "\n💰 Enter currency (EUR/GBP/USD): ").strip().upper()
            if currency not in currencies:
                print(f"❌ Invalid currency: {currency}")
                continue

            scenario = input(
                "📈 Enter scenario (normal/stressed): ").strip().lower()
            if scenario not in scenarios:
                print(f"❌ Invalid scenario: {scenario}")
                continue

            return currency, scenario
        except KeyboardInterrupt:
            print("\n\n👋 Exiting...")
            sys.exit(0)
        except Exception as e:
            print(f"❌ Error: {e}")


def run_sabr_calibration(currency: str, scenario: str):
    """Run SABR calibration for specific currency/scenario"""
    print(f"\n🔄 Running SABR calibration for {currency} {scenario}...")

    try:
        start_time = time.time()
        sabr_results = calibrate_sabr_demo(currency, scenario)
        elapsed = time.time() - start_time

        print(
            f"   ✅ SABR completed in {elapsed:.1f}s: {len(sabr_results)} buckets")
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

        print(
            f"   ✅ SSVI completed in {elapsed:.1f}s: {len(ssvi_results)} buckets")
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
        cursor = con.execute(
            "SELECT model, COUNT(*) FROM smile_run GROUP BY model")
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
        print(
            f"   ✅ Generated governance metrics: Health Score = {metrics.overall_health_score:.1f}")

        # Test alerts generation
        print("   Testing alerts generation...")
        alerts = governance_service.generate_alerts(limit=5)
        print(f"   ✅ Generated {len(alerts)} alerts")

        # Test arbitrage violations
        print("   Testing arbitrage violations...")
        violations = governance_service.generate_arbitrage_violations("normal")
        print(
            f"   ✅ Generated {len(violations['violations'])} arbitrage violations")

        print("   🎯 Governance integration successful!")
        return True

    except Exception as e:
        print(f"   ❌ Governance integration failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def start_governance_server():
    """Start the governance server"""
    print("\n🚀 Starting governance server...")
    print("   Run this command in a new terminal:")
    print("   python -m src.server.governance_server")
    print("\n   Then open: http://localhost:8000")


def main():
    """Main interactive loop"""
    print("🚀 Interactive Governance Demo for Story 4.6")
    print("=" * 60)
    print("💡 Choose which calibrations to run step by step")
    print("💡 Save computation time by running only what you need")
    print("=" * 60)

    # Create database schema first
    create_database_schema()

    while True:
        try:
            show_menu()
            choice = input("\n🎯 Enter your choice (1-7): ").strip()

            if choice == "1":
                # Run SABR only
                currency, scenario = get_user_choice()
                sabr_results = run_sabr_calibration(currency, scenario)
                if sabr_results:
                    persist_calibration_results(
                        currency, scenario, sabr_results=sabr_results)

            elif choice == "2":
                # Run SSVI only
                currency, scenario = get_user_choice()
                ssvi_results = run_ssvi_calibration(currency, scenario)
                if ssvi_results:
                    persist_calibration_results(
                        currency, scenario, ssvi_results=ssvi_results)

            elif choice == "3":
                # Run both SABR + SSVI
                currency, scenario = get_user_choice()
                print(f"\n🔄 Running both models for {currency} {scenario}...")

                sabr_results = run_sabr_calibration(currency, scenario)
                ssvi_results = run_ssvi_calibration(currency, scenario)

                if sabr_results or ssvi_results:
                    persist_calibration_results(
                        currency, scenario, sabr_results, ssvi_results)

            elif choice == "4":
                # Show database status
                show_database_status()

            elif choice == "5":
                # Test governance integration
                test_governance_integration()

            elif choice == "6":
                # Start governance server
                start_governance_server()

            elif choice == "7":
                # Exit
                print("\n👋 Exiting Interactive Governance Demo...")
                break

            else:
                print("❌ Invalid choice. Please enter 1-7.")

        except KeyboardInterrupt:
            print("\n\n👋 Exiting...")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()
