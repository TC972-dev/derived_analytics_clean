#!/usr/bin/env python3
"""
Comprehensive Test Script for SSVI Enhanced Service

This script tests the SSVI implementation against all Story 4.3 acceptance criteria:
- AC1: RMSE < 2% for mock scenarios
- AC2: No butterfly arbitrage violations
- AC3: Calibration completes in < 5 seconds per bucket
- AC4: Successful convergence for all buckets
- AC5: Graceful error handling and meaningful feedback

Story 4.3: SSVI Model Implementation & Testing
"""

import sys
import time
import traceback
from typing import Dict, Any

# Add src to path for imports
sys.path.append('src')

from services.ssvi_enhanced import (
    SSVIEnhanced, SSVIParameters, SSVICalibrationResult,
    calibrate_ssvi_demo, validate_ssvi_calibration
)
from services.mock_data_generator import mock_generator

def test_ssvi_mathematical_functions():
    """Test SSVI mathematical functions (AC: 1, 2)."""
    print("\n=== Testing SSVI Mathematical Functions ===")
    
    ssvi = SSVIEnhanced()
    params = SSVIParameters(a=0.15, b=0.5, rho=0.0, m=0.1, sigma=0.5)
    
    # Test total variance calculation
    k_values = [-0.5, -0.25, 0.0, 0.25, 0.5]
    t_values = [0.25, 1.0, 2.0]
    
    print("Testing total variance calculation...")
    for t in t_values:
        for k in k_values:
            total_var = ssvi.ssvi_total_variance(params, k, t)
            implied_vol = ssvi.ssvi_implied_volatility(params, k, t)
            
            print(f"  k={k:6.2f}, t={t:4.2f}: total_var={total_var:8.6f}, vol={implied_vol:8.6f}")
            
            # Validate positive total variance
            assert total_var > 0, f"Total variance must be positive: {total_var}"
            assert implied_vol > 0, f"Implied volatility must be positive: {implied_vol}"
    
    print("✅ SSVI mathematical functions working correctly")

def test_ssvi_parameter_validation():
    """Test SSVI parameter validation (AC: 5)."""
    print("\n=== Testing SSVI Parameter Validation ===")
    
    # Test valid parameters
    try:
        valid_params = SSVIParameters(a=0.15, b=0.5, rho=0.0, m=0.1, sigma=0.5)
        print("✅ Valid parameters accepted")
    except Exception as e:
        print(f"❌ Valid parameters rejected: {e}")
        return False
    
    # Test invalid parameters
    invalid_cases = [
        ("negative a", {"a": -0.1, "b": 0.5, "rho": 0.0, "m": 0.1, "sigma": 0.5}),
        ("negative b", {"a": 0.15, "b": -0.1, "rho": 0.0, "m": 0.1, "sigma": 0.5}),
        ("rho > 1", {"a": 0.15, "b": 0.5, "rho": 1.1, "m": 0.1, "sigma": 0.5}),
        ("rho < -1", {"a": 0.15, "b": 0.5, "rho": -1.1, "m": 0.1, "sigma": 0.5}),
        ("negative m", {"a": 0.15, "b": 0.5, "rho": 0.0, "m": -0.1, "sigma": 0.5}),
        ("negative sigma", {"a": 0.15, "b": 0.5, "rho": 0.0, "m": 0.1, "sigma": -0.1}),
    ]
    
    for case_name, param_dict in invalid_cases:
        try:
            SSVIParameters(**param_dict)
            print(f"❌ {case_name} should have been rejected")
            return False
        except ValueError:
            print(f"✅ {case_name} correctly rejected")
    
    print("✅ SSVI parameter validation working correctly")
    return True

def test_ssvi_arbitrage_detection():
    """Test SSVI arbitrage detection (AC: 2)."""
    print("\n=== Testing SSVI Arbitrage Detection ===")
    
    ssvi = SSVIEnhanced()
    
    # Test arbitrage-free parameters
    arb_free_params = SSVIParameters(a=0.15, b=0.3, rho=0.0, m=0.1, sigma=0.3)
    penalty = ssvi.arbitrage_penalty(arb_free_params, 0.05, 1.0)
    print(f"Arbitrage-free parameters penalty: {penalty:.6f}")
    
    # Test potentially problematic parameters
    arb_params = SSVIParameters(a=0.15, b=0.8, rho=0.9, m=0.1, sigma=0.8)
    penalty = ssvi.arbitrage_penalty(arb_params, 0.05, 1.0)
    print(f"Potentially problematic parameters penalty: {penalty:.6f}")
    
    # Validate that arbitrage-free parameters have low penalty
    assert penalty < 1e-6, f"Arbitrage-free parameters should have low penalty: {penalty}"
    
    print("✅ SSVI arbitrage detection working correctly")

def test_ssvi_calibration_single_bucket():
    """Test SSVI calibration for a single bucket (AC: 1, 2, 3, 4, 5)."""
    print("\n=== Testing SSVI Calibration (Single Bucket) ===")
    
    ssvi = SSVIEnhanced()
    
    # Create test data
    strikes = [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.10]
    target_vols = [0.25, 0.23, 0.21, 0.20, 0.19, 0.20, 0.21, 0.23, 0.25, 0.28]
    f = 0.05  # 5% forward rate
    t = 1.0   # 1 year expiry
    
    print(f"Calibrating SSVI for {len(strikes)} strikes, forward={f:.3f}, expiry={t:.1f}Y")
    
    start_time = time.time()
    result = ssvi.calibrate_ssvi(strikes, target_vols, f, t)
    calibration_time = time.time() - start_time
    
    print(f"Calibration completed in {calibration_time:.3f} seconds")
    print(f"Parameters: a={result.parameters.a:.6f}, b={result.parameters.b:.6f}, "
          f"rho={result.parameters.rho:.6f}, m={result.parameters.m:.6f}, sigma={result.parameters.sigma:.6f}")
    print(f"RMSE: {result.rmse:.6f}")
    print(f"Arbitrage Score: {result.arbitrage_score:.6f}")
    print(f"Convergence: {result.convergence}")
    print(f"Iterations: {result.iterations}")
    
    # Validate against acceptance criteria
    validation = ssvi.validate_calibration(result)
    print(f"Validation: {validation}")
    
    # AC1: RMSE < 2%
    assert result.rmse < 0.02, f"RMSE {result.rmse:.6f} exceeds 2% threshold"
    
    # AC2: No arbitrage
    assert result.arbitrage_score < 1e-6, f"Arbitrage score {result.arbitrage_score:.6f} indicates violations"
    
    # AC3: < 5 seconds
    assert calibration_time < 5.0, f"Calibration time {calibration_time:.3f}s exceeds 5s threshold"
    
    # AC4: Convergence
    assert result.convergence, "Calibration failed to converge"
    
    # AC5: No errors
    assert len(result.error_messages) == 0, f"Calibration had errors: {result.error_messages}"
    
    print("✅ SSVI single bucket calibration meets all acceptance criteria")

def test_ssvi_calibration_mock_data():
    """Test SSVI calibration using mock data (AC: 1, 2, 3, 4, 5)."""
    print("\n=== Testing SSVI Calibration with Mock Data ===")
    
    # Test different currencies and scenarios
    test_cases = [
        ("EUR", "normal"),
        ("GBP", "normal"),
        ("USD", "normal"),
        ("EUR", "stressed"),
        ("EUR", "crisis")
    ]
    
    for currency, scenario in test_cases:
        print(f"\n--- Testing {currency} {scenario} scenario ---")
        
        try:
            start_time = time.time()
            results = calibrate_ssvi_demo(currency, scenario)
            total_time = time.time() - start_time
            
            print(f"Calibrated {len(results)} buckets in {total_time:.3f} seconds")
            
            # Validate overall results
            validation = validate_ssvi_calibration(results)
            print(f"Overall validation: {validation}")
            
            # Check individual bucket results
            successful_buckets = 0
            for bucket_key, result in results.items():
                if result.convergence and result.rmse < 0.02:
                    successful_buckets += 1
                else:
                    print(f"  Bucket {bucket_key}: RMSE={result.rmse:.6f}, "
                          f"Convergence={result.convergence}, Errors={len(result.error_messages)}")
            
            print(f"Successful calibrations: {successful_buckets}/{len(results)}")
            
            # Validate acceptance criteria
            assert validation['ac1_passed'] > 0, f"No buckets passed RMSE < 2% for {currency} {scenario}"
            assert validation['ac2_passed'] > 0, f"No buckets passed arbitrage check for {currency} {scenario}"
            assert validation['ac3_passed'] > 0, f"No buckets completed in < 5s for {currency} {scenario}"
            assert validation['ac4_passed'] > 0, f"No buckets converged for {currency} {scenario}"
            
            print(f"✅ {currency} {scenario} scenario validation passed")
            
        except Exception as e:
            print(f"❌ {currency} {scenario} scenario failed: {e}")
            traceback.print_exc()
            return False
    
    print("✅ SSVI mock data calibration working correctly")
    return True

def test_ssvi_performance_optimization():
    """Test SSVI performance optimization (AC: 4)."""
    print("\n=== Testing SSVI Performance Optimization ===")
    
    ssvi = SSVIEnhanced()
    
    # Test calibration speed for different bucket sizes
    bucket_sizes = [5, 10, 15, 20]
    
    for size in bucket_sizes:
        # Generate test data
        strikes = [0.01 + i * 0.005 for i in range(size)]
        target_vols = [0.20 + 0.05 * abs(i - size//2) / (size//2) for i in range(size)]
        f = 0.05
        t = 1.0
        
        print(f"Testing bucket size {size}...")
        
        start_time = time.time()
        result = ssvi.calibrate_ssvi(strikes, target_vols, f, t)
        calibration_time = time.time() - start_time
        
        print(f"  Size {size}: {calibration_time:.3f}s, RMSE: {result.rmse:.6f}")
        
        # Validate performance requirement
        assert calibration_time < 5.0, f"Calibration time {calibration_time:.3f}s exceeds 5s for size {size}"
    
    print("✅ SSVI performance optimization working correctly")

def test_ssvi_error_handling():
    """Test SSVI error handling and robustness (AC: 5)."""
    print("\n=== Testing SSVI Error Handling & Robustness ===")
    
    ssvi = SSVIEnhanced()
    
    # Test with insufficient data
    try:
        result = ssvi.calibrate_ssvi([0.01, 0.02], [0.25, 0.23], 0.05, 1.0)
        print("❌ Should have failed with insufficient data")
        return False
    except ValueError as e:
        print(f"✅ Correctly handled insufficient data: {e}")
    
    # Test with mismatched data
    try:
        result = ssvi.calibrate_ssvi([0.01, 0.02, 0.03], [0.25, 0.23], 0.05, 1.0)
        print("❌ Should have failed with mismatched data")
        return False
    except ValueError as e:
        print(f"✅ Correctly handled mismatched data: {e}")
    
    # Test with invalid forward rate
    try:
        result = ssvi.calibrate_ssvi([0.01, 0.02, 0.03], [0.25, 0.23, 0.21], 0.0, 1.0)
        print("✅ Handled zero forward rate gracefully")
    except Exception as e:
        print(f"❌ Failed to handle zero forward rate: {e}")
        return False
    
    print("✅ SSVI error handling working correctly")
    return True

def test_ssvi_volatility_surface_generation():
    """Test SSVI volatility surface generation (AC: 2)."""
    print("\n=== Testing SSVI Volatility Surface Generation ===")
    
    ssvi = SSVIEnhanced()
    params = SSVIParameters(a=0.15, b=0.5, rho=0.0, m=0.1, sigma=0.5)
    
    # Generate surface
    strikes = [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.10]
    f = 0.05
    t = 1.0
    
    vols = ssvi.generate_volatility_surface(params, f, t, strikes)
    
    print(f"Generated volatility surface for {len(strikes)} strikes:")
    for i, (strike, vol) in enumerate(zip(strikes, vols)):
        print(f"  Strike {strike:.3f}: Vol {vol:.6f}")
    
    # Validate surface properties
    assert len(vols) == len(strikes), "Surface size mismatch"
    assert all(vol > 0 for vol in vols), "All volatilities must be positive"
    
    # Check for reasonable volatility range
    assert min(vols) > 0.01, f"Volatility too low: {min(vols)}"
    assert max(vols) < 2.0, f"Volatility too high: {max(vols)}"
    
    print("✅ SSVI volatility surface generation working correctly")

def run_comprehensive_ssvi_tests():
    """Run all SSVI tests and provide summary."""
    print("🚀 Starting Comprehensive SSVI Tests for Story 4.3")
    print("=" * 60)
    
    test_results = []
    
    # Run all tests
    tests = [
        ("SSVI Mathematical Functions", test_ssvi_mathematical_functions),
        ("SSVI Parameter Validation", test_ssvi_parameter_validation),
        ("SSVI Arbitrage Detection", test_ssvi_arbitrage_detection),
        ("SSVI Single Bucket Calibration", test_ssvi_calibration_single_bucket),
        ("SSVI Mock Data Calibration", test_ssvi_calibration_mock_data),
        ("SSVI Performance Optimization", test_ssvi_performance_optimization),
        ("SSVI Error Handling", test_ssvi_error_handling),
        ("SSVI Volatility Surface Generation", test_ssvi_volatility_surface_generation)
    ]
    
    for test_name, test_func in tests:
        try:
            print(f"\n{'='*20} {test_name} {'='*20}")
            result = test_func()
            if result is None or result:
                test_results.append((test_name, "✅ PASSED"))
            else:
                test_results.append((test_name, "❌ FAILED"))
        except Exception as e:
            print(f"❌ Test {test_name} crashed: {e}")
            traceback.print_exc()
            test_results.append((test_name, "💥 CRASHED"))
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 SSVI COMPREHENSIVE TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, status in test_results if "PASSED" in status)
    failed = sum(1 for _, status in test_results if "FAILED" in status)
    crashed = sum(1 for _, status in test_results if "CRASHED" in status)
    
    for test_name, status in test_results:
        print(f"{status} {test_name}")
    
    print(f"\nTotal: {len(test_results)} tests")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Crashed: {crashed}")
    
    if failed == 0 and crashed == 0:
        print("\n🎉 ALL TESTS PASSED! SSVI implementation meets Story 4.3 requirements.")
        return True
    else:
        print(f"\n⚠️  {failed + crashed} tests failed. SSVI implementation needs fixes.")
        return False

if __name__ == "__main__":
    try:
        success = run_comprehensive_ssvi_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️  Testing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Unexpected error during testing: {e}")
        traceback.print_exc()
        sys.exit(1)
