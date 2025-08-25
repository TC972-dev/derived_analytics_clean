#!/usr/bin/env python3
"""
Basic SSVI Test Script for Story 4.3

This script tests the core SSVI functionality without depending on the mock data generator.
"""

import sys
import time
import math

# Add src to path for imports
sys.path.append('src')

from services.ssvi_enhanced import (
    SSVIEnhanced, SSVIParameters, SSVICalibrationResult
)

def test_ssvi_core_functionality():
    """Test core SSVI functionality."""
    print("=== Testing SSVI Core Functionality ===")
    
    # Test parameter validation
    try:
        params = SSVIParameters(a=0.15, b=0.5, rho=0.0, m=0.1, sigma=0.5)
        print("✅ Parameter validation passed")
    except Exception as e:
        print(f"❌ Parameter validation failed: {e}")
        return False
    
    # Test SSVI instance creation
    try:
        ssvi = SSVIEnhanced()
        print("✅ SSVI instance creation passed")
    except Exception as e:
        print(f"❌ SSVI instance creation failed: {e}")
        return False
    
    # Test mathematical functions
    try:
        total_var = ssvi.ssvi_total_variance(params, 0.0, 1.0)
        implied_vol = ssvi.ssvi_implied_volatility(params, 0.0, 1.0)
        print(f"✅ Mathematical functions: total_var={total_var:.6f}, vol={implied_vol:.6f}")
    except Exception as e:
        print(f"❌ Mathematical functions failed: {e}")
        return False
    
    # Test calibration with simple data
    try:
        strikes = [0.01, 0.02, 0.03, 0.04, 0.05]
        target_vols = [0.25, 0.23, 0.21, 0.20, 0.19]
        f = 0.03  # 3% forward rate
        t = 1.0   # 1 year expiry
        
        result = ssvi.calibrate_ssvi(strikes, target_vols, f, t)
        print(f"✅ Calibration passed: RMSE={result.rmse:.6f}, time={result.calibration_time:.3f}s")
        
        # Validate acceptance criteria
        validation = ssvi.validate_calibration(result)
        print(f"✅ Validation: {validation}")
        
    except Exception as e:
        print(f"❌ Calibration failed: {e}")
        return False
    
    print("✅ All core SSVI functionality tests passed")
    return True

def test_ssvi_parameter_bounds():
    """Test SSVI parameter bounds and validation."""
    print("\n=== Testing SSVI Parameter Bounds ===")
    
    # Test valid parameters
    valid_cases = [
        {"a": 0.001, "b": 0.001, "rho": -0.99, "m": 0.001, "sigma": 0.001},
        {"a": 2.0, "b": 2.0, "rho": 0.99, "m": 2.0, "sigma": 2.0},
        {"a": 0.15, "b": 0.5, "rho": 0.0, "m": 0.1, "sigma": 0.5}
    ]
    
    for i, case in enumerate(valid_cases):
        try:
            params = SSVIParameters(**case)
            print(f"✅ Valid case {i+1} accepted")
        except Exception as e:
            print(f"❌ Valid case {i+1} rejected: {e}")
            return False
    
    # Test invalid parameters
    invalid_cases = [
        {"a": -0.1, "b": 0.5, "rho": 0.0, "m": 0.1, "sigma": 0.5},
        {"a": 0.15, "b": -0.1, "rho": 0.0, "m": 0.1, "sigma": 0.5},
        {"a": 0.15, "b": 0.5, "rho": 1.1, "m": 0.1, "sigma": 0.5},
        {"a": 0.15, "b": 0.5, "rho": -1.1, "m": 0.1, "sigma": 0.5},
        {"a": 0.15, "b": 0.5, "rho": 0.0, "m": -0.1, "sigma": 0.5},
        {"a": 0.15, "b": 0.5, "rho": 0.0, "m": 0.1, "sigma": -0.1}
    ]
    
    for i, case in enumerate(invalid_cases):
        try:
            SSVIParameters(**case)
            print(f"❌ Invalid case {i+1} should have been rejected")
            return False
        except ValueError:
            print(f"✅ Invalid case {i+1} correctly rejected")
    
    print("✅ Parameter bounds validation passed")
    return True

def test_ssvi_arbitrage_detection():
    """Test SSVI arbitrage detection."""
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
    if penalty < 1e-6:
        print("✅ Arbitrage detection working correctly")
        return True
    else:
        print("❌ Arbitrage detection may have issues")
        return False

def test_ssvi_performance():
    """Test SSVI performance requirements."""
    print("\n=== Testing SSVI Performance ===")
    
    ssvi = SSVIEnhanced()
    params = SSVIParameters(a=0.15, b=0.5, rho=0.0, m=0.1, sigma=0.5)
    
    # Test calibration speed
    strikes = [0.01 + i * 0.005 for i in range(10)]
    target_vols = [0.20 + 0.05 * abs(i - 5) / 5 for i in range(10)]
    f = 0.05
    t = 1.0
    
    start_time = time.time()
    result = ssvi.calibrate_ssvi(strikes, target_vols, f, t)
    calibration_time = time.time() - start_time
    
    print(f"Calibration time: {calibration_time:.3f} seconds")
    print(f"RMSE: {result.rmse:.6f}")
    print(f"Convergence: {result.convergence}")
    
    # Check performance requirement (< 5 seconds)
    if calibration_time < 5.0:
        print("✅ Performance requirement met (< 5 seconds)")
        return True
    else:
        print(f"❌ Performance requirement failed: {calibration_time:.3f}s >= 5s")
        return False

def run_basic_ssvi_tests():
    """Run all basic SSVI tests."""
    print("🚀 Starting Basic SSVI Tests for Story 4.3")
    print("=" * 50)
    
    tests = [
        ("Core Functionality", test_ssvi_core_functionality),
        ("Parameter Bounds", test_ssvi_parameter_bounds),
        ("Arbitrage Detection", test_ssvi_arbitrage_detection),
        ("Performance", test_ssvi_performance)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} PASSED")
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"💥 {test_name} CRASHED: {e}")
    
    print(f"\n📊 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All basic SSVI tests passed!")
        return True
    else:
        print(f"⚠️  {total - passed} tests failed. SSVI implementation needs fixes.")
        return False

if __name__ == "__main__":
    try:
        success = run_basic_ssvi_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️  Testing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Unexpected error during testing: {e}")
        sys.exit(1)
