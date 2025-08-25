#!/usr/bin/env python3
"""
Simple SSVI Test Script
Test basic SSVI functionality without full demo
"""

import sys
sys.path.insert(0, '.')

from src.services.ssvi_enhanced import SSVIEnhanced
from src.services.mock_data_generator import mock_generator

def test_ssvi_simple():
    """Simple SSVI test."""
    print("🧪 Simple SSVI Test")
    print("=" * 40)
    
    try:
        # Initialize SSVI service
        ssvi = SSVIEnhanced()
        print("✅ SSVI service initialized")
        
        # Get mock data for one bucket only
        print("\n📊 Getting mock data...")
        data = mock_generator.generate_calibration_data('EUR', 'normal')
        first_bucket = list(data.keys())[0]
        bucket_data = data[first_bucket]
        
        print(f"✅ Testing bucket: {first_bucket}")
        print(f"   Strikes: {[f'{s:.4f}' for s in bucket_data['strikes']]}")
        print(f"   Vols: {[f'{v:.4f}' for v in bucket_data['volatilities']]}")
        print(f"   Forward: {bucket_data['forward_rate']:.6f}")
        print(f"   Expiry: {bucket_data['expiry']}")
        
        # Test SSVI calibration
        print("\n🔄 Testing SSVI calibration...")
        result = ssvi.calibrate_ssvi(
            bucket_data['strikes'], 
            bucket_data['volatilities'], 
            bucket_data['forward_rate'], 
            ssvi._parse_expiry_to_years(bucket_data['expiry'])
        )
        
        print(f"✅ Calibration completed:")
        print(f"   RMSE: {result.rmse:.6f}")
        print(f"   Convergence: {result.convergence}")
        print(f"   Time: {result.calibration_time:.3f}s")
        print(f"   Iterations: {result.iterations}")
        
        # Test volatility surface generation
        print("\n📊 Testing volatility surface...")
        strikes = [0.8, 0.9, 1.0, 1.1, 1.2]
        surface = ssvi.generate_volatility_surface(
            result.parameters, 
            bucket_data['forward_rate'], 
            ssvi._parse_expiry_to_years(bucket_data['expiry']), 
            strikes
        )
        print(f"✅ Surface generated: {[f'{v:.6f}' for v in surface]}")
        
        print("\n🎯 Simple SSVI Test Complete!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_ssvi_simple()
    sys.exit(0 if success else 1)
