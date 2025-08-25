"""
Test script for the Basis Analysis API
Demonstrates event_premium and calendar_forward calculations
"""

import requests
import json
from datetime import datetime


def test_basis_api():
    """Test the basis analysis API endpoints"""
    
    base_url = "http://localhost:8005"
    
    print("🧪 Testing Basis Analysis API")
    print("=" * 50)
    
    # Test 1: Event Premium Calculation
    print("\n1️⃣ Testing Event Premium Calculation")
    print("-" * 40)
    
    event_premium_data = {
        "sigma_implied": 50.0,      # 1M10Y ATM vol
        "time_horizon": 1/12,       # 1 month
        "event_variance": 40.0,     # ECB event variance
        "ccy": "EUR",
        "window_days": 60
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/basis/event_premium",
            json=event_premium_data,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Event Premium Calculation Successful")
            print(f"   Background Vol: {result['data']['background_vol']:.1f} nvol")
            print(f"   Event Premium: {result['data']['event_premium']:.1f} nvol")
            print(f"   Event Share: {result['data']['event_share']*100:.0f}%")
            print(f"   Z-Score: {result['data']['zscore']:.2f}σ")
            print(f"   Quality: {result['data']['quality_flag']}")
            print(f"   Record ID: {result['data']['record_id']}")
        else:
            print(f"❌ Event Premium Calculation Failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    
    # Test 2: Calendar Forward Calculation
    print("\n2️⃣ Testing Calendar Forward Calculation")
    print("-" * 40)
    
    calendar_forward_data = {
        "sigma_short": 47.0,        # 3M10Y ATM vol
        "sigma_long": 44.0,         # 6M10Y ATM vol
        "expiry_short": 0.25,       # 3 months
        "expiry_long": 0.50,        # 6 months
        "realized_forward": 38.5,   # EWMA forecast
        "ccy": "EUR",
        "window_days": 60
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/basis/calendar_forward",
            json=calendar_forward_data,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Calendar Forward Calculation Successful")
            print(f"   Forward Vol: {result['data']['forward_vol']:.1f} nvol")
            print(f"   Realized Forward: {result['data']['realized_forward']:.1f} nvol")
            print(f"   Residual: {result['data']['residual']:.1f} nvol")
            print(f"   Z-Score: {result['data']['zscore']:.2f}σ")
            print(f"   Hedge Ratio: {result['data']['hedge_ratio']:.2f}")
            print(f"   Quality: {result['data']['quality_flag']}")
            print(f"   Record ID: {result['data']['record_id']}")
        else:
            print(f"❌ Calendar Forward Calculation Failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    
    # Test 3: Get Basis Summary
    print("\n3️⃣ Testing Basis Summary")
    print("-" * 40)
    
    try:
        response = requests.get(f"{base_url}/api/basis/summary/EUR", timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Basis Summary Retrieved Successfully")
            print(f"   Currency: {result['currency']}")
            
            if result['summary']['event_premium']['count'] > 0:
                ep = result['summary']['event_premium']
                print(f"   Event Premium Records: {ep['count']}")
                print(f"   Avg Basis: {ep['avg_basis']:.2f} nvol")
                print(f"   Avg Z-Score: {ep['avg_zscore']:.2f}σ")
            
            if result['summary']['calendar_forward']['count'] > 0:
                cf = result['summary']['calendar_forward']
                print(f"   Calendar Forward Records: {cf['count']}")
                print(f"   Avg Basis: {cf['avg_basis']:.2f} nvol")
                print(f"   Avg Z-Score: {cf['avg_zscore']:.2f}σ")
        else:
            print(f"❌ Basis Summary Failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    
    # Test 4: Get Recent Snapshots
    print("\n4️⃣ Testing Recent Snapshots")
    print("-" * 40)
    
    try:
        response = requests.get(f"{base_url}/api/basis/snapshots?limit=5", timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Recent Snapshots Retrieved Successfully")
            print(f"   Total Records: {result['count']}")
            
            for i, snapshot in enumerate(result['snapshots'][:3]):
                print(f"   {i+1}. {snapshot['ccy']} {snapshot['basis_type']}")
                print(f"      Basis: {snapshot['basis_bp']:.2f} nvol")
                print(f"      Z-Score: {snapshot['zscore']:.2f}σ")
                print(f"      Quality: {snapshot['quality_flag']}")
        else:
            print(f"❌ Recent Snapshots Failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    
    # Test 5: Run Complete Job
    print("\n5️⃣ Testing Complete Basis Job")
    print("-" * 40)
    
    try:
        response = requests.post(f"{base_url}/api/basis/run_job/EUR", timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Complete Basis Job Successful")
            print(f"   Status: {result['job_results']['status']}")
            print(f"   Message: {result['job_results']['message']}")
            
            if 'event_premium' in result['job_results']:
                ep = result['job_results']['event_premium']
                print(f"   Event Premium: {ep['event_premium']:.1f} nvol")
            
            if 'calendar_forward' in result['job_results']:
                cf = result['job_results']['calendar_forward']
                print(f"   Calendar Forward: {cf['forward_vol']:.1f} nvol")
        else:
            print(f"❌ Complete Basis Job Failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    
    print("\n" + "=" * 50)
    print("🏁 Basis API Testing Complete")


def test_invalid_inputs():
    """Test API with invalid inputs to verify validation"""
    
    base_url = "http://localhost:8005"
    
    print("\n🧪 Testing Invalid Input Validation")
    print("=" * 50)
    
    # Test invalid event premium (event variance > implied variance)
    print("\n1️⃣ Testing Invalid Event Premium")
    print("-" * 40)
    
    invalid_event_data = {
        "sigma_implied": 30.0,      # Low implied vol
        "time_horizon": 1/12,       # 1 month
        "event_variance": 100.0,    # Very high event variance
        "ccy": "EUR",
        "window_days": 60
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/basis/event_premium",
            json=invalid_event_data,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Invalid Event Premium Handled Correctly")
            print(f"   Quality Flag: {result['data']['quality_flag']}")
            print(f"   Background Vol: {result['data']['background_vol']:.1f} nvol")
        else:
            print(f"❌ Invalid Event Premium Test Failed: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    
    # Test invalid calendar forward (short expiry >= long expiry)
    print("\n2️⃣ Testing Invalid Calendar Forward")
    print("-" * 40)
    
    invalid_calendar_data = {
        "sigma_short": 47.0,
        "sigma_long": 44.0,
        "expiry_short": 0.50,       # Same as long expiry
        "expiry_long": 0.50,
        "realized_forward": 38.5,
        "ccy": "EUR",
        "window_days": 60
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/basis/calendar_forward",
            json=invalid_calendar_data,
            timeout=10
        )
        
        if response.status_code == 400:
            print("✅ Invalid Calendar Forward Correctly Rejected")
            print(f"   Error: {response.json()['detail']}")
        else:
            print(f"❌ Invalid Calendar Forward Should Have Been Rejected: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")


if __name__ == "__main__":
    print("🚀 Starting Basis API Tests")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        test_basis_api()
        test_invalid_inputs()
    except KeyboardInterrupt:
        print("\n⏹️  Testing interrupted by user")
    except Exception as e:
        print(f"\n💥 Testing failed with error: {e}")
    
    print("\n✨ All tests completed!")
