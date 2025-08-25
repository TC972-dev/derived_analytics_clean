#!/usr/bin/env python3
"""
Simplified governance test to isolate the issue
"""

import sys
sys.path.insert(0, '.')

def test_step_by_step():
    """Test each step individually to find where it gets stuck"""
    print("🧪 Testing Governance Demo Step by Step")
    print("=" * 50)
    
    try:
        # Step 1: Test imports
        print("✅ Step 1: Testing imports...")
        from src.services.sabr_enhanced import calibrate_sabr_demo
        from src.services.ssvi_enhanced import calibrate_ssvi_demo
        from src.services.governance_service import GovernanceService
        print("   All imports successful")
        
        # Step 2: Test SABR calibration (single bucket)
        print("\n✅ Step 2: Testing SABR calibration...")
        print("   Running SABR for EUR normal...")
        sabr_results = calibrate_sabr_demo("EUR", "normal")
        print(f"   SABR completed: {len(sabr_results)} buckets")
        
        # Step 3: Test SSVI calibration (single bucket)
        print("\n✅ Step 3: Testing SSVI calibration...")
        print("   Running SSVI for EUR normal...")
        ssvi_results = calibrate_ssvi_demo("EUR", "normal")
        print(f"   SSVI completed: {len(ssvi_results)} buckets")
        
        # Step 4: Test governance service
        print("\n✅ Step 4: Testing governance service...")
        governance_service = GovernanceService()
        print("   Governance service initialized")
        
        # Step 5: Test basic governance functions
        print("\n✅ Step 5: Testing governance functions...")
        try:
            metrics = governance_service.generate_governance_metrics("normal")
            print(f"   Metrics generated: Health Score = {metrics.overall_health_score:.1f}")
        except Exception as e:
            print(f"   Metrics failed: {e}")
        
        print("\n🎯 All steps completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed at step: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_step_by_step()
    sys.exit(0 if success else 1)
