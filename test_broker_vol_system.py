#!/usr/bin/env python3
"""
Test script for Broker Vol Analytics system.
Validates core components and configuration.
"""

import os
import sys
import sqlite3
import json
from pathlib import Path


def test_configuration():
    """Test configuration loading."""
    print("🔧 Testing Configuration...")

    try:
        from src.core.config_extended import settings

        # Test basic settings
        assert len(settings.CURRENCIES) > 0, "No currencies configured"
        assert len(settings.EXPIRIES) > 0, "No expiries configured"
        assert len(settings.TENORS) > 0, "No tenors configured"

        # Test SABR config
        assert hasattr(settings, 'SABR'), "SABR configuration missing"
        assert settings.SABR.lambda_smooth > 0, "Invalid SABR smooth lambda"

        # Test ensemble config
        assert hasattr(settings, 'ENSEMBLE'), "Ensemble configuration missing"
        assert settings.ENSEMBLE.method in [
            'softmax', 'inverse_rmse'], "Invalid ensemble method"

        print("✅ Configuration validation passed")
        return True

    except Exception as e:
        print(f"❌ Configuration validation failed: {e}")
        return False


def test_database_schema():
    """Test database schema and tables."""
    print("🗄️  Testing Database Schema...")

    try:
        from src.core.config_extended import settings

        # Check if database exists
        db_path = Path(settings.DB_PATH)
        if not db_path.exists():
            print(f"⚠️  Database not found at {db_path}")
            return False

        # Connect and check tables
        con = sqlite3.connect(settings.DB_PATH)
        cursor = con.cursor()

        required_tables = [
            "quotes", "metric_history", "smile_run", "smile_nodes",
            "smile_alerts", "calendar_arb_flags", "smile_ensemble", "smile_ensemble_nodes"
        ]

        existing_tables = []
        for table in required_tables:
            try:
                cursor.execute(
                    f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
                if cursor.fetchone():
                    existing_tables.append(table)
            except:
                pass

        con.close()

        if len(existing_tables) >= 4:  # At least core tables
            print(
                f"✅ Database schema validation passed ({len(existing_tables)}/{len(required_tables)} tables)")
            return True
        else:
            print(
                f"⚠️  Missing tables: {set(required_tables) - set(existing_tables)}")
            return False

    except Exception as e:
        print(f"❌ Database schema validation failed: {e}")
        return False


def test_utility_functions():
    """Test utility functions."""
    print("🔧 Testing Utility Functions...")

    try:
        from src.core.util_maturity import parse_expiry_to_years, parse_tenor_to_years

        # Test maturity parsing
        assert parse_expiry_to_years("1M") > 0, "Invalid 1M expiry parsing"
        assert parse_expiry_to_years("1Y") == 1.0, "Invalid 1Y expiry parsing"
        assert parse_tenor_to_years("5Y") == 5.0, "Invalid 5Y tenor parsing"

        from src.core.util_option_math import normal_call_delta, strike_from_call_delta

        # Test option math
        f, k, sigma, t = 0.02, 0.02, 0.005, 1.0
        delta = normal_call_delta(f, k, sigma, t)
        assert 0 < delta < 1, "Invalid delta calculation"

        strike_calc = strike_from_call_delta(f, delta, sigma, t)
        assert abs(strike_calc - k) < 1e-6, "Strike inversion failed"

        print("✅ Utility functions validation passed")
        return True

    except Exception as e:
        print(f"❌ Utility functions validation failed: {e}")
        return False


def test_service_imports():
    """Test service module imports."""
    print("📦 Testing Service Imports...")

    try:
        # Test core services
        from src.services.curve import forward_rate
        from src.services.sabr import hagan_normal_vol
        from src.services.ssvi import ssvi_total_variance
        from src.services.ensemble import blend_bucket

        print("✅ Service imports validation passed")
        return True

    except Exception as e:
        print(f"❌ Service imports validation failed: {e}")
        return False


def test_api_routers():
    """Test API router imports."""
    print("🌐 Testing API Routers...")

    try:
        from src.api.routers.health import router as health_router
        from src.api.routers.ensemble import router as ensemble_router

        print("✅ API routers validation passed")
        return True

    except Exception as e:
        print(f"❌ API routers validation failed: {e}")
        return False


def test_scheduler():
    """Test job scheduler."""
    print("⏰ Testing Job Scheduler...")

    try:
        from src.jobs.scheduler import get_scheduler_status

        status = get_scheduler_status()
        assert "status" in status, "Invalid scheduler status response"

        print("✅ Job scheduler validation passed")
        return True

    except Exception as e:
        print(f"❌ Job scheduler validation failed: {e}")
        return False


def main():
    """Run all tests."""
    print("🚀 Broker Vol Analytics System Validation")
    print("=" * 50)

    tests = [
        test_configuration,
        test_database_schema,
        test_utility_functions,
        test_service_imports,
        test_api_routers,
        test_scheduler
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test {test.__name__} crashed: {e}")

    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} passed")

    if passed == total:
        print("🎉 All tests passed! System is ready.")
        return 0
    else:
        print("⚠️  Some tests failed. Check the output above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
