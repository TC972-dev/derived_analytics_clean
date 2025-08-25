#!/usr/bin/env python3
"""
Enhanced SSVI Model Demo for Broker Vol Analytics

This script demonstrates the SSVI model capabilities including:
- Parameter validation and bounds
- Mathematical functions
- Calibration with synthetic data
- Arbitrage detection
- Volatility surface generation
- Performance testing

Story 4.3: SSVI Model Implementation & Testing
"""

import sys
import time
import math

# Add src to path for imports
sys.path.append('src')

from services.ssvi_enhanced_simple import (
    SSVIEnhanced, SSVIParameters, SSVICalibrationResult,
    calibrate_ssvi_demo_simple
)

def demo_ssvi_parameters():
    """Demonstrate SSVI parameter validation and bounds."""
    print("=== SSVI Parameter Validation Demo ===")
    
    # Test valid parameters
    print("Testing valid parameter combinations:")
    valid_cases = [
        {"a": 0.15, "b": 0.5, "rho": 0.0, "m": 0.1, "sigma": 0.5},
        {"a": 0.20, "b": 0.3, "rho": -0.5, "m": 0.05, "sigma": 0.4},
        {"a": 0.10, "b": 0.8, "rho": 0.7, "m": 0.15, "sigma": 0.6}
    ]
    
    for i, case in enumerate(valid_cases):
        try:
            params = SSVIParameters(**case)
            print(f"  Case {i+1}: ✅ Valid - a={params.a:.3f}, b={params.b:.3f}, "
                  f"rho={params.rho:.3f}, m={params.m:.3f}, sigma={params.sigma:.3f}")
        except Exception as e:
            print(f"  Case {i+1}: ❌ Invalid - {e}")
    
    # Test invalid parameters
    print("\nTesting invalid parameter combinations:")
    invalid_cases = [
        {"a": -0.1, "b": 0.5, "rho": 0.0, "m": 0.1, "sigma": 0.5},
        {"a": 0.15, "b": 0.5, "rho": 1.1, "m": 0.1, "sigma": 0.5},
        {"a": 0.15, "b": 0.5, "rho": 0.0, "m": -0.1, "sigma": 0.5}
    ]
    
    for i, case in enumerate(invalid_cases):
        try:
            SSVIParameters(**case)
            print(f"  Case {i+1}: ❌ Should have been rejected")
        except ValueError as e:
            print(f"  Case {i+1}: ✅ Correctly rejected - {e}")
    
    print()

def demo_ssvi_mathematical_functions():
    """Demonstrate SSVI mathematical functions."""
    print("=== SSVI Mathematical Functions Demo ===")
    
    ssvi = SSVIEnhanced()
    params = SSVIParameters(a=0.15, b=0.5, rho=0.0, m=0.1, sigma=0.5)
    
    print(f"SSVI Parameters: a={params.a:.3f}, b={params.b:.3f}, "
          f"rho={params.rho:.3f}, m={params.m:.3f}, sigma={params.sigma:.3f}")
    
    # Test total variance calculation
    print("\nTotal Variance Calculation:")
    k_values = [-0.5, -0.25, 0.0, 0.25, 0.5]
    t_values = [0.25, 1.0, 2.0]
    
    for t in t_values:
        print(f"  Time to expiry: {t:.2f} years")
        for k in k_values:
            total_var = ssvi.ssvi_total_variance(params, k, t)
            implied_vol = ssvi.ssvi_implied_volatility(params, k, t)
            print(f"    k={k:6.2f}: total_var={total_var:8.6f}, vol={implied_vol:8.6f}")
        print()
    
    print()

def demo_ssvi_calibration():
    """Demonstrate SSVI calibration with synthetic data."""
    print("=== SSVI Calibration Demo ===")
    
    ssvi = SSVIEnhanced()
    
    # Create realistic test data (swaption-like)
    strikes = [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.10]
    target_vols = [0.25, 0.23, 0.21, 0.20, 0.19, 0.20, 0.21, 0.23, 0.25, 0.28]
    f = 0.05  # 5% forward rate
    t = 1.0   # 1 year expiry
    
    print(f"Calibrating SSVI for {len(strikes)} strikes:")
    print(f"  Forward rate: {f:.3f}")
    print(f"  Expiry: {t:.1f} years")
    print(f"  Strike range: {min(strikes):.3f} - {max(strikes):.3f}")
    print(f"  Volatility range: {min(target_vols):.3f} - {max(target_vols):.3f}")
    
    # Perform calibration
    start_time = time.time()
    result = ssvi.calibrate_ssvi(strikes, target_vols, f, t)
    total_time = time.time() - start_time
    
    print(f"\nCalibration Results:")
    print(f"  Parameters: a={result.parameters.a:.6f}, b={result.parameters.b:.6f}, "
          f"rho={result.parameters.rho:.6f}, m={result.parameters.m:.6f}, sigma={result.parameters.sigma:.6f}")
    print(f"  RMSE: {result.rmse:.6f}")
    print(f"  Arbitrage Score: {result.arbitrage_score:.6f}")
    print(f"  Convergence: {result.convergence}")
    print(f"  Iterations: {result.iterations}")
    print(f"  Calibration Time: {result.calibration_time:.3f} seconds")
    print(f"  Total Time: {total_time:.3f} seconds")
    
    # Validate against acceptance criteria
    validation = ssvi.validate_calibration(result)
    print(f"\nValidation Results:")
    for key, value in validation.items():
        if key != 'overall_passed':
            status = "✅ PASSED" if value else "❌ FAILED"
            print(f"  {key}: {status}")
    
    print(f"Overall: {'✅ PASSED' if validation['overall_passed'] else '❌ FAILED'}")
    print()

def demo_ssvi_arbitrage_detection():
    """Demonstrate SSVI arbitrage detection."""
    print("=== SSVI Arbitrage Detection Demo ===")
    
    ssvi = SSVIEnhanced()
    
    # Test different parameter sets
    test_cases = [
        ("Arbitrage-Free", {"a": 0.15, "b": 0.3, "rho": 0.0, "m": 0.1, "sigma": 0.3}),
        ("Potentially Problematic", {"a": 0.15, "b": 0.8, "rho": 0.9, "m": 0.1, "sigma": 0.8}),
        ("High Vol of Vol", {"a": 0.15, "b": 0.5, "rho": 0.0, "m": 0.1, "sigma": 1.5}),
        ("Extreme Correlation", {"a": 0.15, "b": 0.5, "rho": 0.95, "m": 0.1, "sigma": 0.5})
    ]
    
    f = 0.05  # 5% forward rate
    t = 1.0   # 1 year expiry
    
    for case_name, param_dict in test_cases:
        try:
            params = SSVIParameters(**param_dict)
            penalty = ssvi.arbitrage_penalty(params, f, t)
            
            status = "ARBITRAGE_FREE" if penalty < 1e-6 else "ARBITRAGE_VIOLATION"
            print(f"{case_name}:")
            print(f"  Parameters: a={params.a:.3f}, b={params.b:.3f}, "
                  f"rho={params.rho:.3f}, m={params.m:.3f}, sigma={params.sigma:.3f}")
            print(f"  Penalty: {penalty:.6f}")
            print(f"  Status: {status}")
            print()
            
        except Exception as e:
            print(f"{case_name}: ❌ Error - {e}")
            print()
    
    print()

def demo_ssvi_volatility_surface():
    """Demonstrate SSVI volatility surface generation."""
    print("=== SSVI Volatility Surface Generation Demo ===")
    
    ssvi = SSVIEnhanced()
    
    # Use calibrated parameters from previous demo
    params = SSVIParameters(a=0.15, b=0.5, rho=0.0, m=0.1, sigma=0.5)
    f = 0.05  # 5% forward rate
    t = 1.0   # 1 year expiry
    
    # Generate surface for different strikes
    strikes = [0.01 + i * 0.01 for i in range(20)]  # 0.01 to 0.20
    
    print(f"Generating volatility surface:")
    print(f"  Parameters: a={params.a:.3f}, b={params.b:.3f}, "
          f"rho={params.rho:.3f}, m={params.m:.3f}, sigma={params.sigma:.3f}")
    print(f"  Forward rate: {f:.3f}")
    print(f"  Expiry: {t:.1f} years")
    print(f"  Strike range: {min(strikes):.3f} - {max(strikes):.3f}")
    
    # Generate surface
    vols = ssvi.generate_volatility_surface(params, f, t, strikes)
    
    print(f"\nVolatility Surface (selected strikes):")
    for i in range(0, len(strikes), 2):  # Show every other strike
        strike = strikes[i]
        vol = vols[i]
        log_moneyness = math.log(strike / f) if f > 0 and strike > 0 else 0.0
        print(f"  Strike {strike:.3f} (k={log_moneyness:6.3f}): Vol {vol:.6f}")
    
    # Calculate some statistics
    min_vol = min(vols)
    max_vol = max(vols)
    avg_vol = sum(vols) / len(vols)
    
    print(f"\nSurface Statistics:")
    print(f"  Minimum volatility: {min_vol:.6f}")
    print(f"  Maximum volatility: {max_vol:.6f}")
    print(f"  Average volatility: {avg_vol:.6f}")
    print(f"  Volatility range: {max_vol - min_vol:.6f}")
    
    print()

def demo_ssvi_performance():
    """Demonstrate SSVI performance characteristics."""
    print("=== SSVI Performance Demo ===")
    
    ssvi = SSVIEnhanced()
    
    # Test different bucket sizes
    bucket_sizes = [5, 10, 15, 20]
    f = 0.05
    t = 1.0
    
    print(f"Performance testing with different bucket sizes:")
    print(f"  Forward rate: {f:.3f}")
    print(f"  Expiry: {t:.1f} years")
    print()
    
    results = []
    for size in bucket_sizes:
        # Generate test data
        strikes = [0.01 + i * 0.005 for i in range(size)]
        target_vols = [0.20 + 0.05 * abs(i - size//2) / (size//2) for i in range(size)]
        
        # Measure calibration time
        start_time = time.time()
        result = ssvi.calibrate_ssvi(strikes, target_vols, f, t)
        calibration_time = time.time() - start_time
        
        # Validate performance
        validation = ssvi.validate_calibration(result)
        
        results.append({
            'size': size,
            'calibration_time': calibration_time,
            'rmse': result.rmse,
            'convergence': result.convergence,
            'performance_met': calibration_time < 5.0
        })
        
        print(f"  Bucket size {size:2d}: {calibration_time:.3f}s, "
              f"RMSE: {result.rmse:.6f}, "
              f"Convergence: {result.convergence}, "
              f"Performance: {'✅ MET' if calibration_time < 5.0 else '❌ FAILED'}")
    
    # Summary
    met_count = sum(1 for r in results if r['performance_met'])
    total_count = len(results)
    
    print(f"\nPerformance Summary:")
    print(f"  Performance requirement met: {met_count}/{total_count} buckets")
    print(f"  Success rate: {met_count/total_count*100:.1f}%")
    
    if met_count == total_count:
        print("  ✅ All buckets meet performance requirement (< 5 seconds)")
    else:
        print(f"  ⚠️  {total_count - met_count} buckets exceed performance requirement")
    
    print()

def run_ssvi_demo():
    """Run the complete SSVI demo."""
    print("🚀 Enhanced SSVI Model Demo for Broker Vol Analytics")
    print("=" * 60)
    print("Story 4.3: SSVI Model Implementation & Testing")
    print("=" * 60)
    
    try:
        # Run all demo functions
        demo_ssvi_parameters()
        demo_ssvi_mathematical_functions()
        demo_ssvi_calibration()
        demo_ssvi_arbitrage_detection()
        demo_ssvi_volatility_surface()
        demo_ssvi_performance()
        
        print("🎉 SSVI Demo completed successfully!")
        print("\nKey Features Demonstrated:")
        print("  ✅ Parameter validation and bounds checking")
        print("  ✅ Mathematical functions (total variance, implied volatility)")
        print("  ✅ Model calibration with synthetic data")
        print("  ✅ Arbitrage detection and penalties")
        print("  ✅ Volatility surface generation")
        print("  ✅ Performance testing and optimization")
        
        return True
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    try:
        success = run_ssvi_demo()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️  Demo interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Unexpected error during demo: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
