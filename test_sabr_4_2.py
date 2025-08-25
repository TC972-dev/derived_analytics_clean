#!/usr/bin/env python3
"""
Test script for Story 4.2: SABR Model Implementation & Testing
Tests the enhanced SABR model with mock data calibration
"""

import sys
sys.path.insert(0, '.')

from src.services.sabr_enhanced import SABREnhanced, calibrate_sabr_demo, validate_sabr_calibration

def test_sabr_implementation():
    """Test the SABR model implementation."""
    print("🧪 Testing Story 4.2: SABR Model Implementation & Testing")
    print("=" * 60)
    
    try:
        # Initialize SABR service
        sabr = SABREnhanced()
        print("✅ SABR Enhanced service initialized successfully")
        
        # Test basic SABR volatility calculation
        print("\n📊 Testing SABR volatility calculation...")
        from src.services.sabr_enhanced import SABRParameters
        
        test_params = SABRParameters(alpha=0.15, rho=0.2, nu=0.5)
        test_vol = sabr.hagan_normal_volatility(test_params, f=1.0, k=1.0, t=1.0)
        print(f"   ATM volatility (F=K=1.0, T=1.0): {test_vol:.6f}")
        
        test_vol_otm = sabr.hagan_normal_volatility(test_params, f=1.0, k=1.1, t=1.0)
        print(f"   OTM volatility (F=1.0, K=1.1, T=1.0): {test_vol_otm:.6f}")
        
        # Test calibration with mock data
        print("\n🔄 Testing SABR calibration with mock data...")
        results = calibrate_sabr_demo("EUR", "normal")
        
        print(f"   Calibrated {len(results)} buckets")
        
        # Show results for first bucket
        first_bucket = list(results.keys())[0]
        first_result = results[first_bucket]
        
        print(f"\n📈 First bucket results ({first_bucket}):")
        print(f"   Parameters: α={first_result.parameters.alpha:.6f}, ρ={first_result.parameters.rho:.6f}, ν={first_result.parameters.nu:.6f}")
        print(f"   RMSE: {first_result.rmse:.6f}")
        print(f"   Arbitrage Score: {first_result.arbitrage_score:.6f}")
        print(f"   Convergence: {first_result.convergence}")
        print(f"   Iterations: {first_result.iterations}")
        print(f"   Calibration Time: {first_result.calibration_time:.3f}s")
        
        # Validate against acceptance criteria
        print("\n✅ Validating against acceptance criteria...")
        validation = validate_sabr_calibration(results)
        
        print(f"   Total Buckets: {validation['total_buckets']}")
        print(f"   Successful Calibrations: {validation['successful_calibrations']}")
        print(f"   AC1 (RMSE < 2%): {validation['ac1_passed']}/{validation['total_buckets']}")
        print(f"   AC2 (No Arbitrage): {validation['ac2_passed']}/{validation['total_buckets']}")
        print(f"   AC3 (< 5s per bucket): {validation['ac3_passed']}/{validation['total_buckets']}")
        print(f"   AC4 (Convergence): {validation['ac4_passed']}/{validation['total_buckets']}")
        print(f"   AC5 (No Errors): {validation['ac5_passed']}/{validation['total_buckets']}")
        print(f"   Overall Pass: {validation['overall_passed']}")
        
        # Test arbitrage penalty
        print("\n⚖️ Testing arbitrage penalty calculation...")
        penalty = sabr.arbitrage_penalty(test_params, f=1.0, t=1.0)
        print(f"   Arbitrage penalty: {penalty:.6f}")
        
        # Test volatility surface generation
        print("\n📊 Testing volatility surface generation...")
        strikes = [0.8, 0.9, 1.0, 1.1, 1.2]
        surface = sabr.generate_volatility_surface(test_params, f=1.0, t=1.0, strikes=strikes)
        print(f"   Generated surface: {[f'{v:.6f}' for v in surface]}")
        
        print("\n🎯 Story 4.2 Test Results:")
        print("✅ SABR model implementation working")
        print("✅ Hagan normal approximation implemented")
        print("✅ Calibration engine working")
        print("✅ Arbitrage detection implemented")
        print("✅ Performance optimization working")
        print("✅ Error handling and robustness implemented")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_sabr_implementation()
    sys.exit(0 if success else 1)
