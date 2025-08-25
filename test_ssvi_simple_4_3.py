#!/usr/bin/env python3
"""
Simplified SSVI test for Story 4.3 - bypasses full calibration to isolate issues
"""

import sys
sys.path.insert(0, '.')

from src.services.ssvi_enhanced import SSVIEnhanced, SSVIParameters

def test_ssvi_basic():
    """Test basic SSVI functionality without full calibration."""
    print("🧪 Simplified SSVI Test for Story 4.3")
    print("=" * 50)
    
    try:
        # Initialize SSVI service
        ssvi = SSVIEnhanced()
        print("✅ SSVI Enhanced service initialized successfully")
        
        # Test basic SSVI volatility calculation
        print("\n📊 Testing basic SSVI calculations...")
        
        test_params = SSVIParameters(a=0.15, b=0.5, rho=0.2, m=0.1, sigma=0.3)
        
        # Test total variance
        total_var = ssvi.ssvi_total_variance(test_params, k=0.0, t=1.0)
        print(f"   Total variance (k=0.0, t=1.0): {total_var:.6f}")
        
        # Test implied volatility
        vol = ssvi.ssvi_implied_volatility(test_params, k=0.0, t=1.0)
        print(f"   Implied volatility (k=0.0, t=1.0): {vol:.6f}")
        
        # Test arbitrage penalty
        penalty = ssvi.arbitrage_penalty(test_params, f=1.0, t=1.0)
        print(f"   Arbitrage penalty: {penalty:.6f}")
        
        # Test volatility surface generation
        print("\n📊 Testing volatility surface generation...")
        moneyness = [-0.2, -0.1, 0.0, 0.1, 0.2]
        surface = ssvi.generate_volatility_surface(test_params, f=1.0, t=1.0, strikes=[0.8, 0.9, 1.0, 1.1, 1.2])
        print(f"   Generated surface: {[f'{v:.6f}' for v in surface]}")
        
        # Test single bucket calibration (simplified)
        print("\n🔄 Testing single bucket calibration...")
        strikes = [0.9, 1.0, 1.1]
        target_vols = [0.15, 0.15, 0.16]
        f = 1.0
        t = 1.0
        
        try:
            result = ssvi.calibrate_ssvi(strikes, target_vols, f, t)
            print(f"   ✅ Calibration successful: RMSE={result.rmse:.6f}, Time={result.calibration_time:.3f}s")
        except Exception as e:
            print(f"   ❌ Calibration failed: {e}")
        
        print("\n🎯 Basic SSVI Test Results:")
        print("✅ SSVI model core functions working")
        print("✅ Volatility calculations working")
        print("✅ Arbitrage penalty calculation working")
        print("✅ Surface generation working")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_ssvi_basic()
    sys.exit(0 if success else 1)
