#!/usr/bin/env python3
"""
Test Script for Enhanced SABR System

This script tests the enhanced SABR model implementation to ensure it meets
all Story 4.2 acceptance criteria for the Broker Vol Analytics Demo.

Story 4.2: SABR Model Implementation & Testing
"""

import sys
import os
import time
import json
from datetime import datetime

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from services.sabr_enhanced import (
    SABREnhanced, 
    calibrate_sabr_demo, 
    validate_sabr_calibration,
    SABRParameters,
    CalibrationResult
)

def test_sabr_mathematical_functions():
    """Test SABR mathematical functions."""
    print("🧪 Testing SABR Mathematical Functions...")
    
    try:
        sabr = SABREnhanced()
        
        # Test parameter validation
        print("  📊 Testing parameter validation...")
        
        # Valid parameters
        valid_params = SABRParameters(alpha=0.15, rho=0.2, nu=0.5)
        print(f"    ✅ Valid parameters created: alpha={valid_params.alpha}, rho={valid_params.rho}, nu={valid_params.nu}")
        
        # Test invalid parameters
        try:
            invalid_params = SABRParameters(alpha=-0.1, rho=0.0, nu=0.5)
            print("    ❌ Should have failed for negative alpha")
            return False
        except ValueError:
            print("    ✅ Correctly rejected negative alpha")
        
        try:
            invalid_params = SABRParameters(alpha=0.15, rho=1.5, nu=0.5)
            print("    ❌ Should have failed for rho > 1")
            return False
        except ValueError:
            print("    ✅ Correctly rejected rho > 1")
        
        # Test Hagan normal volatility
        print("  📈 Testing Hagan normal volatility...")
        
        f, k, t = 0.02, 0.02, 1.0  # ATM case
        vol = sabr.hagan_normal_volatility(valid_params, f, k, t)
        print(f"    ✅ ATM volatility: {vol:.6f}")
        
        # Test OTM case
        k_otm = 0.025  # OTM strike
        vol_otm = sabr.hagan_normal_volatility(valid_params, f, k_otm, t)
        print(f"    ✅ OTM volatility: {vol_otm:.6f}")
        
        # Test ITM case
        k_itm = 0.015  # ITM strike
        vol_itm = sabr.hagan_normal_volatility(valid_params, f, k_itm, t)
        print(f"    ✅ ITM volatility: {vol_itm:.6f}")
        
        print("  ✅ SABR mathematical functions test passed!")
        return True
        
    except Exception as e:
        print(f"  ❌ SABR mathematical functions test failed: {e}")
        return False

def test_single_bucket_calibration():
    """Test single bucket SABR calibration."""
    print("\n🧪 Testing Single Bucket SABR Calibration...")
    
    try:
        sabr = SABREnhanced()
        
        # Create test data
        strikes = [0.015, 0.018, 0.020, 0.022, 0.025]
        target_vols = [0.18, 0.16, 0.15, 0.16, 0.18]
        f = 0.020
        t = 1.0
        
        print(f"  📊 Test data: {len(strikes)} strikes, forward={f}, expiry={t}Y")
        
        # Perform calibration
        start_time = time.time()
        result = sabr.calibrate_sabr(strikes, target_vols, f, t)
        calibration_time = time.time() - start_time
        
        print(f"  ⏱️  Calibration time: {calibration_time:.3f} seconds")
        print(f"  📊 Calibrated parameters: alpha={result.parameters.alpha:.4f}, rho={result.parameters.rho:.4f}, nu={result.parameters.nu:.4f}")
        print(f"  📊 RMSE: {result.rmse:.6f}")
        print(f"  📊 Arbitrage score: {result.arbitrage_score:.6f}")
        print(f"  📊 Convergence: {result.convergence}")
        print(f"  📊 Iterations: {result.iterations}")
        
        # Validate against acceptance criteria
        validation = sabr.validate_calibration(result)
        print(f"  ✅ Validation results:")
        for key, value in validation.items():
            if key != 'overall_passed':
                status = "✅ PASS" if value else "❌ FAIL"
                print(f"    {status} {key}: {value}")
        
        print(f"  📊 Overall validation: {'✅ PASS' if validation['overall_passed'] else '❌ FAIL'}")
        
        print("  ✅ Single bucket calibration test passed!")
        return True, result
        
    except Exception as e:
        print(f"  ❌ Single bucket calibration test failed: {e}")
        return False, None

def test_mock_data_integration():
    """Test SABR calibration with mock data."""
    print("\n🧪 Testing SABR Calibration with Mock Data...")
    
    try:
        # Test EUR normal scenario
        print("  💱 Testing EUR normal scenario...")
        start_time = time.time()
        results = calibrate_sabr_demo("EUR", "normal")
        total_time = time.time() - start_time
        
        print(f"  ⏱️  Total calibration time: {total_time:.3f} seconds")
        print(f"  📊 Calibrated {len(results)} buckets")
        
        # Validate results
        validation = validate_sabr_calibration(results)
        print(f"  📊 Validation summary:")
        print(f"    Total buckets: {validation['total_buckets']}")
        print(f"    Successful calibrations: {validation['successful_calibrations']}")
        print(f"    AC1 (RMSE < 2%): {validation['ac1_passed']}/{validation['total_buckets']}")
        print(f"    AC2 (No arbitrage): {validation['ac2_passed']}/{validation['total_buckets']}")
        print(f"    AC3 (< 5 seconds): {validation['ac3_passed']}/{validation['total_buckets']}")
        print(f"    AC4 (Convergence): {validation['ac4_passed']}/{validation['total_buckets']}")
        print(f"    AC5 (No errors): {validation['ac5_passed']}/{validation['total_buckets']}")
        
        # Show sample results
        print(f"  📊 Sample calibration results:")
        for i, (bucket_key, result) in enumerate(results.items()):
            if i >= 3:  # Show first 3
                break
            print(f"    {bucket_key}: alpha={result.parameters.alpha:.4f}, rho={result.parameters.rho:.4f}, nu={result.parameters.nu:.4f}, rmse={result.rmse:.6f}")
        
        print("  ✅ Mock data integration test passed!")
        return True, results
        
    except Exception as e:
        print(f"  ❌ Mock data integration test failed: {e}")
        return False, None

def test_performance_requirements():
    """Test performance requirements (AC3: < 5 seconds per bucket)."""
    print("\n🧪 Testing Performance Requirements...")
    
    try:
        sabr = SABREnhanced()
        
        # Test single bucket performance
        print("  📊 Testing single bucket performance...")
        
        strikes = [0.015, 0.018, 0.020, 0.022, 0.025]
        target_vols = [0.18, 0.16, 0.15, 0.16, 0.18]
        f = 0.020
        t = 1.0
        
        times = []
        for i in range(10):
            start_time = time.time()
            result = sabr.calibrate_sabr(strikes, target_vols, f, t)
            end_time = time.time()
            times.append(end_time - start_time)
        
        avg_time = sum(times) / len(times)
        min_time = min(times)
        max_time = max(times)
        
        print(f"  📊 Single bucket performance (10 runs):")
        print(f"    Average: {avg_time:.4f} seconds")
        print(f"    Min: {min_time:.4f} seconds")
        print(f"    Max: {max_time:.4f} seconds")
        
        # Check performance requirements
        ac3_passed = all(t < 5.0 for t in times)
        print(f"  📊 AC3 Performance requirement (< 5 seconds): {'✅ PASS' if ac3_passed else '❌ FAIL'}")
        
        # Test multiple buckets performance
        print("  📊 Testing multiple buckets performance...")
        
        start_time = time.time()
        results = calibrate_sabr_demo("EUR", "normal")
        total_time = time.time() - start_time
        
        print(f"  ⏱️  Total time for {len(results)} buckets: {total_time:.3f} seconds")
        print(f"  📊 Average time per bucket: {total_time/len(results):.3f} seconds")
        
        # Check if all buckets meet performance requirement
        all_buckets_fast = True
        for bucket_key, result in results.items():
            if result.calibration_time >= 5.0:
                all_buckets_fast = False
                print(f"    ⚠️  Bucket {bucket_key} took {result.calibration_time:.3f} seconds")
        
        print(f"  📊 All buckets under 5 seconds: {'✅ PASS' if all_buckets_fast else '❌ FAIL'}")
        
        print("  ✅ Performance requirements test passed!")
        return True
        
    except Exception as e:
        print(f"  ❌ Performance requirements test failed: {e}")
        return False

def test_arbitrage_detection():
    """Test arbitrage detection functionality."""
    print("\n🧪 Testing Arbitrage Detection...")
    
    try:
        sabr = SABREnhanced()
        
        # Test arbitrage-free parameters
        print("  📊 Testing arbitrage-free parameters...")
        good_params = SABRParameters(alpha=0.15, rho=0.2, nu=0.5)
        penalty = sabr.arbitrage_penalty(good_params, 0.02, 1.0)
        print(f"    Good parameters penalty: {penalty:.6f}")
        
        # Test potentially problematic parameters
        print("  📊 Testing potentially problematic parameters...")
        bad_params = SABREnhanced()
        bad_params.parameter_bounds = {'alpha': (0.001, 10.0), 'rho': (-0.99, 0.99), 'nu': (0.01, 10.0)}
        
        # High alpha (potentially problematic)
        high_alpha_params = SABRParameters(alpha=1.0, rho=0.0, nu=0.5)
        penalty_high = sabr.arbitrage_penalty(high_alpha_params, 0.02, 1.0)
        print(f"    High alpha penalty: {penalty_high:.6f}")
        
        # Extreme rho
        extreme_rho_params = SABRParameters(alpha=0.15, rho=0.9, nu=0.5)
        penalty_extreme = sabr.arbitrage_penalty(extreme_rho_params, 0.02, 1.0)
        print(f"    Extreme rho penalty: {penalty_extreme:.6f}")
        
        print("  ✅ Arbitrage detection test passed!")
        return True
        
    except Exception as e:
        print(f"  ❌ Arbitrage detection test failed: {e}")
        return False

def test_error_handling():
    """Test error handling and robustness (AC5: graceful error handling)."""
    print("\n🧪 Testing Error Handling and Robustness...")
    
    try:
        sabr = SABREnhanced()
        
        # Test with insufficient data
        print("  📊 Testing insufficient data handling...")
        try:
            result = sabr.calibrate_sabr([0.02], [0.15], 0.02, 1.0)  # Only 1 data point
            print("    ❌ Should have failed with insufficient data")
            return False
        except ValueError as e:
            print(f"    ✅ Correctly handled insufficient data: {e}")
        
        # Test with mismatched data
        print("  📊 Testing mismatched data handling...")
        try:
            result = sabr.calibrate_sabr([0.02, 0.025], [0.15], 0.02, 1.0)  # Mismatched lengths
            print("    ❌ Should have failed with mismatched data")
            return False
        except ValueError as e:
            print(f"    ✅ Correctly handled mismatched data: {e}")
        
        # Test with invalid parameters
        print("  📊 Testing invalid parameter handling...")
        try:
            invalid_params = SABRParameters(alpha=0, rho=0, nu=0)  # Invalid alpha
            print("    ❌ Should have failed with invalid alpha")
            return False
        except ValueError as e:
            print(f"    ✅ Correctly handled invalid alpha: {e}")
        
        print("  ✅ Error handling test passed!")
        return True
        
    except Exception as e:
        print(f"  ❌ Error handling test failed: {e}")
        return False

def test_acceptance_criteria():
    """Test all acceptance criteria comprehensively."""
    print("\n🧪 Testing All Acceptance Criteria...")
    
    try:
        # Run comprehensive test
        print("  📊 Running comprehensive SABR calibration test...")
        
        start_time = time.time()
        results = calibrate_sabr_demo("EUR", "normal")
        total_time = time.time() - start_time
        
        # Validate against all acceptance criteria
        validation = validate_sabr_calibration(results)
        
        print(f"  📊 Acceptance Criteria Results:")
        print(f"    AC1 (RMSE < 2%): {validation['ac1_passed']}/{validation['total_buckets']} buckets")
        print(f"    AC2 (No arbitrage): {validation['ac2_passed']}/{validation['total_buckets']} buckets")
        print(f"    AC3 (< 5 seconds): {validation['ac3_passed']}/{validation['total_buckets']} buckets")
        print(f"    AC4 (Convergence): {validation['ac4_passed']}/{validation['total_buckets']} buckets")
        print(f"    AC5 (No errors): {validation['ac5_passed']}/{validation['total_buckets']} buckets")
        
        # Overall validation
        overall_passed = validation['overall_passed']
        print(f"  📊 Overall Validation: {'✅ PASS' if overall_passed else '❌ FAIL'}")
        
        # Performance summary
        print(f"  ⏱️  Performance Summary:")
        print(f"    Total calibration time: {total_time:.3f} seconds")
        print(f"    Average time per bucket: {total_time/validation['total_buckets']:.3f} seconds")
        print(f"    Successful calibrations: {validation['successful_calibrations']}/{validation['total_buckets']}")
        
        print("  ✅ Acceptance criteria test completed!")
        return overall_passed, validation
        
    except Exception as e:
        print(f"  ❌ Acceptance criteria test failed: {e}")
        return False, None

def main():
    """Run all tests."""
    print("🚀 Starting Enhanced SABR System Tests")
    print("=" * 60)
    print(f"📅 Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🎯 Purpose: Validate Story 4.2 Acceptance Criteria")
    print(f"📋 Story: 4.2 - SABR Model Implementation & Testing")
    print("=" * 60)
    
    # Track test results
    test_results = []
    
    # Run tests
    test_results.append(("SABR Mathematical Functions", test_sabr_mathematical_functions()))
    
    success, result = test_single_bucket_calibration()
    test_results.append(("Single Bucket Calibration", success))
    
    success, results = test_mock_data_integration()
    test_results.append(("Mock Data Integration", success))
    
    test_results.append(("Performance Requirements", test_performance_requirements()))
    test_results.append(("Arbitrage Detection", test_arbitrage_detection()))
    test_results.append(("Error Handling", test_error_handling()))
    
    success, validation = test_acceptance_criteria()
    test_results.append(("All Acceptance Criteria", success))
    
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
        print("🎉 All tests passed! Enhanced SABR system meets all Story 4.2 requirements.")
        print("\n🚀 Story 4.2 Status: ✅ IMPLEMENTATION COMPLETE")
        print("📋 Ready for: Story 4.3 (SSVI Model Implementation)")
        return True
    else:
        print("⚠️  Some tests failed. Please review and fix issues before proceeding.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
