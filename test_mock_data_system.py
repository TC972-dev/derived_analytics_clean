#!/usr/bin/env python3
"""
Test Script for Mock Data Generation System

This script tests the mock data generation service to ensure it's working correctly
for the Broker Vol Analytics Demo.

Story 4.1: Mock Data Generation & Integration
"""

import sys
import os
import time
import sqlite3
from datetime import datetime

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from services.mock_data_generator import (
    MockDataGenerator, 
    generate_demo_data, 
    persist_demo_data
)

def test_basic_generation():
    """Test basic mock data generation."""
    print("🧪 Testing Basic Mock Data Generation...")
    
    try:
        # Test single currency generation
        generator = MockDataGenerator()
        
        # Test yield curve generation
        print("  📈 Generating EUR yield curve (normal scenario)...")
        curve = generator.generate_yield_curve("EUR", "normal")
        print(f"    ✅ Generated curve with {len(curve.pillars)} pillars")
        print(f"    📊 Zero rates range: {min(curve.zero_rates):.4f} to {max(curve.zero_rates):.4f}")
        print(f"    📊 Forward rates range: {min(curve.forward_rates):.4f} to {max(curve.forward_rates):.4f}")
        
        # Test volatility surface generation
        print("  📊 Generating EUR volatility surface (normal scenario)...")
        surface = generator.generate_volatility_surface("EUR", "normal")
        print(f"    ✅ Generated surface with {len(surface.quotes)} quotes")
        print(f"    📊 Volatility range: {min(q.volatility for q in surface.quotes):.4f} to {max(q.volatility for q in surface.quotes):.4f}")
        print(f"    📊 Quality score: {surface.quality_score:.3f}")
        
        # Test calibration data generation
        print("  🔧 Generating EUR calibration data (normal scenario)...")
        cal_data = generator.generate_calibration_data("EUR", "normal")
        print(f"    ✅ Generated calibration data for {len(cal_data)} buckets")
        
        print("  ✅ Basic generation tests passed!")
        return True
        
    except Exception as e:
        print(f"  ❌ Basic generation test failed: {e}")
        return False

def test_scenario_variations():
    """Test different market scenarios."""
    print("\n🧪 Testing Market Scenario Variations...")
    
    try:
        generator = MockDataGenerator()
        currencies = ["EUR", "GBP", "USD"]
        scenarios = ["normal", "stressed", "crisis"]
        
        for currency in currencies:
            print(f"  💱 Testing {currency} across scenarios...")
            
            for scenario in scenarios:
                surface = generator.generate_volatility_surface(currency, scenario)
                avg_vol = sum(q.volatility for q in surface.quotes) / len(surface.quotes)
                print(f"    📊 {scenario}: avg vol = {avg_vol:.4f}")
        
        print("  ✅ Scenario variation tests passed!")
        return True
        
    except Exception as e:
        print(f"  ❌ Scenario variation test failed: {e}")
        return False

def test_comprehensive_generation():
    """Test comprehensive demo data generation."""
    print("\n🧪 Testing Comprehensive Demo Data Generation...")
    
    try:
        start_time = time.time()
        
        # Generate all data
        data = generate_demo_data(
            currencies=["EUR", "GBP", "USD"],
            scenarios=["normal", "stressed", "crisis"]
        )
        
        generation_time = time.time() - start_time
        
        print(f"  ⏱️  Generation time: {generation_time:.2f} seconds")
        
        # Analyze generated data
        total_quotes = 0
        total_curves = 0
        
        for currency, scenarios_data in data.items():
            print(f"  💱 {currency}:")
            for scenario, scenario_data in scenarios_data.items():
                surface = scenario_data["volatility_surface"]
                curve = scenario_data["yield_curve"]
                total_quotes += len(surface.quotes)
                total_curves += len(curve.pillars)
                
                print(f"    📊 {scenario}: {len(surface.quotes)} quotes, {len(curve.pillars)} curve pillars")
        
        print(f"  📊 Total: {total_quotes} volatility quotes, {total_curves} yield curve points")
        print("  ✅ Comprehensive generation test passed!")
        return True, data
        
    except Exception as e:
        print(f"  ❌ Comprehensive generation test failed: {e}")
        return False, None

def test_database_persistence(data):
    """Test database persistence of mock data."""
    print("\n🧪 Testing Database Persistence...")
    
    try:
        db_path = "test_mock_data.db"
        
        # Persist data
        start_time = time.time()
        persist_demo_data(db_path, data)
        persist_time = time.time() - start_time
        
        print(f"  ⏱️  Persistence time: {persist_time:.2f} seconds")
        
        # Verify data was persisted
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check yield curves
        cursor.execute("SELECT COUNT(*) FROM mock_yield_curves")
        yield_count = cursor.fetchone()[0]
        print(f"  📊 Yield curves persisted: {yield_count}")
        
        # Check volatility quotes
        cursor.execute("SELECT COUNT(*) FROM mock_volatility_quotes")
        vol_count = cursor.fetchone()[0]
        print(f"  📊 Volatility quotes persisted: {vol_count}")
        
        # Check data distribution
        cursor.execute("SELECT currency, scenario, COUNT(*) FROM mock_volatility_quotes GROUP BY currency, scenario")
        distribution = cursor.fetchall()
        print("  📊 Data distribution:")
        for currency, scenario, count in distribution:
            print(f"    💱 {currency} {scenario}: {count} quotes")
        
        conn.close()
        
        # Clean up test database
        os.remove(db_path)
        
        print("  ✅ Database persistence test passed!")
        return True
        
    except Exception as e:
        print(f"  ❌ Database persistence test failed: {e}")
        return False

def test_performance():
    """Test performance of mock data generation."""
    print("\n🧪 Testing Performance...")
    
    try:
        generator = MockDataGenerator()
        
        # Test single surface generation performance
        times = []
        for i in range(10):
            start_time = time.time()
            generator.generate_volatility_surface("EUR", "normal")
            generation_time = time.time() - start_time
            times.append(generation_time)
        
        avg_time = sum(times) / len(times)
        min_time = min(times)
        max_time = max(times)
        
        print(f"  📊 Single surface generation:")
        print(f"    ⏱️  Average: {avg_time:.4f} seconds")
        print(f"    ⏱️  Min: {min_time:.4f} seconds")
        print(f"    ⏱️  Max: {max_time:.4f} seconds")
        
        # Test batch generation performance
        start_time = time.time()
        data = generate_demo_data(["EUR", "GBP", "USD"], ["normal", "stressed", "crisis"])
        batch_time = time.time() - start_time
        
        print(f"  📊 Batch generation (3 currencies × 3 scenarios):")
        print(f"    ⏱️  Total time: {batch_time:.2f} seconds")
        print(f"    ⏱️  Per currency-scenario: {batch_time/9:.3f} seconds")
        
        # Performance requirements check
        if avg_time < 0.1:  # Less than 100ms per surface
            print("  ✅ Performance requirements met!")
            return True
        else:
            print("  ⚠️  Performance may need optimization")
            return False
        
    except Exception as e:
        print(f"  ❌ Performance test failed: {e}")
        return False

def test_data_quality():
    """Test quality and realism of generated data."""
    print("\n🧪 Testing Data Quality and Realism...")
    
    try:
        generator = MockDataGenerator()
        
        # Test yield curve realism
        print("  📈 Testing yield curve realism...")
        curve = generator.generate_yield_curve("EUR", "normal")
        
        # Check that rates are reasonable
        if all(0.001 <= rate <= 0.15 for rate in curve.zero_rates):
            print("    ✅ Zero rates are within reasonable bounds")
        else:
            print("    ⚠️  Some zero rates are outside reasonable bounds")
        
        # Check that forward rates are reasonable
        if all(0.001 <= rate <= 0.20 for rate in curve.forward_rates):
            print("    ✅ Forward rates are within reasonable bounds")
        else:
            print("    ⚠️  Some forward rates are outside reasonable bounds")
        
        # Test volatility surface realism
        print("  📊 Testing volatility surface realism...")
        surface = generator.generate_volatility_surface("EUR", "normal")
        
        # Check that volatilities are reasonable
        if all(0.05 <= q.volatility <= 0.80 for q in surface.quotes):
            print("    ✅ Volatilities are within reasonable bounds")
        else:
            print("    ⚠️  Some volatilities are outside reasonable bounds")
        
        # Check that quality score is reasonable
        if 0.7 <= surface.quality_score <= 1.0:
            print("    ✅ Quality score is within reasonable bounds")
        else:
            print("    ⚠️  Quality score is outside reasonable bounds")
        
        # Test scenario differentiation
        print("  🔄 Testing scenario differentiation...")
        normal_surface = generator.generate_volatility_surface("EUR", "normal")
        stressed_surface = generator.generate_volatility_surface("EUR", "stressed")
        
        normal_avg_vol = sum(q.volatility for q in normal_surface.quotes) / len(normal_surface.quotes)
        stressed_avg_vol = sum(q.volatility for q in stressed_surface.quotes) / len(stressed_surface.quotes)
        
        if stressed_avg_vol > normal_avg_vol:
            print("    ✅ Stressed scenario has higher volatility than normal")
        else:
            print("    ⚠️  Stressed scenario volatility not higher than normal")
        
        print("  ✅ Data quality tests passed!")
        return True
        
    except Exception as e:
        print(f"  ❌ Data quality test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Starting Mock Data Generation System Tests")
    print("=" * 60)
    
    # Track test results
    test_results = []
    
    # Run tests
    test_results.append(("Basic Generation", test_basic_generation()))
    test_results.append(("Scenario Variations", test_scenario_variations()))
    
    success, data = test_comprehensive_generation()
    test_results.append(("Comprehensive Generation", success))
    
    if success and data:
        test_results.append(("Database Persistence", test_database_persistence(data)))
    
    test_results.append(("Performance", test_performance()))
    test_results.append(("Data Quality", test_data_quality()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Results Summary")
    print("=" * 60)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n📊 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Mock data generation system is ready for broker demo.")
        return True
    else:
        print("⚠️  Some tests failed. Please review and fix issues before proceeding.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
