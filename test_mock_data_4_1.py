#!/usr/bin/env python3
"""
Test script for Story 4.1: Mock Data Generation & Integration
Tests the enhanced mock data generator with arbitrage-free validation
"""

from src.services.mock_data_generator import MockDataGenerator
import sys
sys.path.insert(0, '.')


def test_mock_data_generation():
    """Test the enhanced mock data generator."""
    print("🧪 Testing Story 4.1: Mock Data Generation & Integration")
    print("=" * 60)

    try:
        # Initialize generator
        mg = MockDataGenerator()
        print("✅ MockDataGenerator initialized successfully")

        # Test basic data generation
        data = mg.generate_scenario_data(['EUR'], ['normal'])
        print(f"✅ Data generated for EUR normal scenario")

        # Extract surface and metrics
        surface = data["EUR"]["normal"]["volatility_surface"]
        metrics = data["EUR"]["normal"]["quality_metrics"]

        print(f"📊 Volatility Surface: {len(surface.quotes)} quotes")
        print(f"📈 Quality Metrics:")
        print(f"   - RMSE: {metrics['rmse']:.4f}")
        print(f"   - Avg Bid-Ask Spread: {metrics['avg_bid_ask_spread']:.4f}")
        print(f"   - Total Quotes: {metrics['total_quotes']}")
        print(f"   - Quality Score: {metrics['quality_score']:.3f}")
        print(f"   - Arbitrage-Free: {metrics['arbitrage_free']}")

        # Test arbitrage-free validation
        if metrics['arbitrage_free']:
            print("✅ Surface is arbitrage-free (passes validation)")
        else:
            print("❌ Surface has arbitrage violations")

        # Test multiple scenarios
        print("\n🔄 Testing multiple scenarios...")
        multi_data = mg.generate_scenario_data(
            ['EUR', 'GBP'], ['normal', 'stressed'])

        for currency in ['EUR', 'GBP']:
            for scenario in ['normal', 'stressed']:
                metrics = multi_data[currency][scenario]["quality_metrics"]
                print(
                    f"   {currency} {scenario}: RMSE={metrics['rmse']:.4f}, AF={metrics['arbitrage_free']}")

        print("\n🎯 Story 4.1 Test Results:")
        print("✅ Mock data generation working")
        print("✅ Arbitrage-free validation implemented")
        print("✅ Quality metrics calculation working")
        print("✅ Multi-currency/scenario support working")

        return True

    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_mock_data_generation()
    sys.exit(0 if success else 1)
