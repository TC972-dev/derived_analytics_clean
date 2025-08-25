#!/usr/bin/env python3
"""
Governance Dashboard Demo Script
Demonstrates all functionality of the Governance & Alert Dashboard
"""

import requests
import json
import time
from datetime import datetime

def print_header(title):
    print("\n" + "="*60)
    print(f"🎯 {title}")
    print("="*60)

def print_section(title):
    print(f"\n📋 {title}")
    print("-" * 40)

def demo_dashboard_overview():
    """Demo 1: Dashboard Overview"""
    print_header("DASHBOARD OVERVIEW & HEALTH STATUS")
    
    try:
        # Root endpoint
        response = requests.get('http://localhost:8004/')
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Dashboard Status: {response.status_code}")
            print(f"📊 Message: {data['message']}")
            print("\n🔗 Available Endpoints:")
            for name, endpoint in data['endpoints'].items():
                print(f"   • {name}: {endpoint}")
        else:
            print(f"❌ Dashboard not accessible: {response.status_code}")
            return False
            
        # Health check
        health_response = requests.get('http://localhost:8004/health')
        if health_response.status_code == 200:
            health_data = health_response.json()
            print(f"\n💚 Health Status: {health_data['status']}")
            print(f"⏰ Timestamp: {datetime.fromtimestamp(health_data['timestamp'])}")
        else:
            print(f"❌ Health check failed: {health_response.status_code}")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ Dashboard overview failed: {e}")
        return False

def demo_arbitrage_violations():
    """Demo 2: Arbitrage Violations Display"""
    print_section("ARBITRAGE VIOLATIONS DISPLAY")
    
    scenarios = ['normal', 'stressed', 'crisis']
    
    for scenario in scenarios:
        try:
            response = requests.get(f'http://localhost:8004/api/governance/violations?scenario={scenario}')
            if response.status_code == 200:
                data = response.json()
                violations = data['violations']
                summary = data['summary']
                
                print(f"\n🌪️  {scenario.upper()} SCENARIO:")
                print(f"   📊 Total Violations: {summary['total_violations']}")
                print(f"   🚨 By Severity:")
                for severity, count in summary['by_severity'].items():
                    print(f"      • {severity.title()}: {count}")
                
                # Show first violation details
                if violations:
                    v = violations[0]
                    print(f"   🔍 Sample Violation:")
                    print(f"      • Type: {v['type']}")
                    print(f"      • Currency: {v['currency']}")
                    print(f"      • Magnitude: {v['violation_magnitude']:.4f}")
                    print(f"      • Threshold: {v['threshold']:.4f}")
            else:
                print(f"❌ {scenario} scenario failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ {scenario} scenario error: {e}")

def demo_alerts_system():
    """Demo 3: Alert Management System"""
    print_section("ALERT MANAGEMENT SYSTEM")
    
    try:
        # Get all alerts
        response = requests.get('http://localhost:8004/api/governance/alerts')
        if response.status_code == 200:
            data = response.json()
            alerts = data['alerts']
            stats = data['statistics']
            
            print(f"📢 Total Alerts: {stats['total_alerts']}")
            print(f"🚨 By Severity:")
            for severity, count in stats['by_severity'].items():
                print(f"   • {severity.title()}: {count}")
            print(f"📊 By Status:")
            for status, count in stats['by_status'].items():
                print(f"   • {status.title()}: {count}")
                
            # Show sample alerts
            print(f"\n🔍 Sample Alerts:")
            for i, alert in enumerate(alerts[:3]):
                print(f"   {i+1}. {alert['type'].title()} Alert")
                print(f"      Severity: {alert['severity']}")
                print(f"      Priority: {alert['priority']}")
                print(f"      Status: {alert['status']}")
                print(f"      Message: {alert['title']}")
                
        else:
            print(f"❌ Alerts endpoint failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Alerts demo failed: {e}")

def demo_governance_metrics():
    """Demo 4: Governance Metrics & KPIs"""
    print_section("GOVERNANCE METRICS & KPIs")
    
    scenarios = ['normal', 'stressed', 'crisis']
    
    for scenario in scenarios:
        try:
            response = requests.get(f'http://localhost:8004/api/governance/metrics?scenario={scenario}')
            if response.status_code == 200:
                data = response.json()
                metrics = data['metrics']
                
                print(f"\n📈 {scenario.upper()} SCENARIO METRICS:")
                print(f"   🏥 Overall Health Score: {metrics['overall_health_score']:.3f}")
                print(f"   ⚡ System Uptime: {metrics['system_uptime']:.3f}")
                print(f"   🚨 Alert Response Time: {metrics['alert_response_time']:.1f}s")
                print(f"   📊 Arbitrage Violation Rate: {metrics['arbitrage_violation_rate']:.3f}")
                print(f"   🔄 Model Divergence Rate: {metrics['model_divergence_rate']:.3f}")
                
                # Show KPIs
                kpis = metrics['kpis']
                print(f"   📋 Key Performance Indicators:")
                print(f"      • Total Alerts (24h): {kpis['total_alerts_24h']}")
                print(f"      • Critical Alerts (24h): {kpis['critical_alerts_24h']}")
                print(f"      • Acknowledged Alerts: {kpis['acknowledged_alerts']}")
                print(f"      • Model Calibration Success: {kpis['model_calibration_success_rate']:.1%}")
                
            else:
                print(f"❌ {scenario} metrics failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ {scenario} metrics error: {e}")

def demo_alert_acknowledgment():
    """Demo 5: Alert Acknowledgment & Audit Trails"""
    print_section("ALERT ACKNOWLEDGMENT & AUDIT TRAILS")
    
    try:
        # Acknowledge an alert
        test_alert_id = "alert_1"
        ack_response = requests.post(f'http://localhost:8004/api/governance/alerts/{test_alert_id}/acknowledge')
        
        if ack_response.status_code == 200:
            ack_data = ack_response.json()
            print(f"✅ Alert Acknowledgment Successful:")
            print(f"   📝 Alert ID: {ack_data['alert_id']}")
            print(f"   📊 Status: {ack_data['status']}")
            print(f"   👤 Acknowledged By: {ack_data['acknowledged_by']}")
            print(f"   ⏰ Time: {ack_data['acknowledged_at']}")
            print(f"   📋 Audit Entry: {ack_data['audit_entry']}")
        else:
            print(f"❌ Alert acknowledgment failed: {ack_response.status_code}")
            
        # Get audit trail
        audit_response = requests.get('http://localhost:8004/api/governance/audit-trail?limit=5')
        if audit_response.status_code == 200:
            audit_data = audit_response.json()
            entries = audit_data['audit_entries']
            
            print(f"\n📜 Recent Audit Trail ({len(entries)} entries):")
            for entry in entries[:3]:
                print(f"   • {entry['action']} - {entry['details']}")
                print(f"     User: {entry['user']}, Time: {entry['timestamp']}")
                
        else:
            print(f"❌ Audit trail failed: {audit_response.status_code}")
            
    except Exception as e:
        print(f"❌ Alert acknowledgment demo failed: {e}")

def demo_alert_filtering():
    """Demo 6: Alert Filtering & Search"""
    print_section("ALERT FILTERING & SEARCH")
    
    try:
        # Test different filters
        filters = [
            ('critical', 'severity'),
            ('active', 'status'),
            ('arbitrage', 'alert_type'),
            ('critical&active', 'severity=critical&status=active')
        ]
        
        for filter_name, filter_param in filters:
            if '&' in filter_param:
                url = f'http://localhost:8004/api/governance/alerts?{filter_param}'
            else:
                url = f'http://localhost:8004/api/governance/alerts?{filter_param}=critical'
                
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                count = len(data['alerts'])
                print(f"🔍 {filter_name.title()} Filter: {count} alerts found")
            else:
                print(f"❌ {filter_name} filter failed: {response.status_code}")
                
    except Exception as e:
        print(f"❌ Alert filtering demo failed: {e}")

def demo_performance():
    """Demo 7: Performance Testing"""
    print_section("PERFORMANCE TESTING")
    
    try:
        # Test dashboard load time
        start_time = time.time()
        response = requests.get('http://localhost:8004/api/governance/metrics')
        load_time = time.time() - start_time
        
        if response.status_code == 200:
            print(f"⚡ Dashboard Load Time: {load_time:.3f}s")
            if load_time < 2.0:
                print("   ✅ Meets requirement (<2s)")
            else:
                print("   ❌ Exceeds requirement")
        else:
            print(f"❌ Performance test failed: {response.status_code}")
            
        # Test alert delivery time
        start_time = time.time()
        response = requests.get('http://localhost:8004/api/governance/alerts?severity=critical')
        alert_time = time.time() - start_time
        
        if response.status_code == 200:
            print(f"🚨 Critical Alert Delivery: {alert_time:.3f}s")
            if alert_time < 1.0:
                print("   ✅ Meets requirement (<1s)")
            else:
                print("   ❌ Exceeds requirement")
                
    except Exception as e:
        print(f"❌ Performance demo failed: {e}")

def main():
    """Run the complete governance dashboard demo"""
    print_header("GOVERNANCE & ALERT DASHBOARD - COMPLETE DEMO")
    print("🚀 Starting comprehensive demonstration of all features...")
    
    # Check if server is running
    try:
        health_response = requests.get('http://localhost:8004/health')
        if health_response.status_code != 200:
            print("❌ Governance server is not running on port 8004")
            print("   Please start the server with: python test_governance_server.py")
            return
    except:
        print("❌ Cannot connect to governance server")
        print("   Please start the server with: python test_governance_server.py")
        return
    
    print("✅ Governance server is running and accessible")
    
    # Run all demos
    demos = [
        demo_dashboard_overview,
        demo_arbitrage_violations,
        demo_alerts_system,
        demo_governance_metrics,
        demo_alert_acknowledgment,
        demo_alert_filtering,
        demo_performance
    ]
    
    success_count = 0
    for demo in demos:
        try:
            if demo():
                success_count += 1
        except Exception as e:
            print(f"❌ Demo {demo.__name__} failed: {e}")
    
    # Final summary
    print_header("DEMO COMPLETION SUMMARY")
    print(f"🎯 Demos Completed: {success_count}/{len(demos)}")
    print(f"📊 Success Rate: {(success_count/len(demos)*100):.1f}%")
    
    if success_count == len(demos):
        print("🎉 All demos completed successfully!")
        print("✅ Governance Dashboard is fully functional with mock data")
        print("🚀 Ready for real data integration (Bloomberg/Refinitiv APIs)")
    else:
        print("⚠️ Some demos had issues - check server status and configuration")
    
    print("\n🔗 Dashboard URL: http://localhost:8004/")
    print("📚 API Documentation: Check the server endpoints above")

if __name__ == "__main__":
    main()
