#!/usr/bin/env python3
"""
Test server for Story 4.6: Governance & Alert Dashboard
This server provides governance and alert management functionality for broker demo
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, List, Any, Optional
import random
import time
import datetime
from enum import Enum

app = FastAPI(
    title="Governance & Alert Dashboard Test Server",
    description="Server for testing Story 4.6 governance and alert functionality",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Alert types and severity levels


class AlertType(str, Enum):
    ARBITRAGE = "arbitrage"
    DIVERGENCE = "divergence"
    SYSTEM = "system"
    PERFORMANCE = "performance"


class AlertSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class AlertStatus(str, Enum):
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"


# Performance optimization: Cache for real-time updates
alert_cache = {}
governance_cache = {}
CACHE_TIMEOUT = 1.0  # 1 second cache for maximum performance


def generate_mock_arbitrage_violations(scenario: str = "normal") -> List[Dict[str, Any]]:
    """Generate mock arbitrage violation data."""
    base_count = {"normal": 2, "stressed": 5, "crisis": 8}.get(scenario, 2)
    violations = []

    for i in range(base_count):
        severity = random.choice(["low", "medium", "high"])
        violation = {
            "id": f"arb_violation_{i+1}",
            "type": "calendar_arbitrage" if i % 2 == 0 else "butterfly_arbitrage",
            "severity": severity,
            "detected_at": (datetime.datetime.utcnow() - datetime.timedelta(minutes=random.randint(1, 60))).isoformat(),
            "currency": random.choice(["EUR", "GBP", "USD"]),
            "expiry": random.choice(["1M", "3M", "6M", "1Y"]),
            "tenor": random.choice(["2Y", "5Y", "10Y"]),
            "violation_magnitude": round(random.uniform(0.001, 0.05), 4),
            "threshold": 0.01,
            "model": random.choice(["SABR", "SSVI"]),
            "status": random.choice(["detected", "investigating", "resolved"]),
            "description": f"{'Calendar' if i % 2 == 0 else 'Butterfly'} arbitrage detected in {random.choice(['wing', 'ATM', 'skew'])} region"
        }
        violations.append(violation)

    return violations


def generate_mock_alerts(alert_type: Optional[str] = None, severity: Optional[str] = None) -> List[Dict[str, Any]]:
    """Generate mock alert data."""
    current_time = time.time()
    cache_key = f"alerts_{alert_type}_{severity}"

    # Check cache
    if cache_key in alert_cache:
        cached_data, cached_time = alert_cache[cache_key]
        if current_time - cached_time < CACHE_TIMEOUT:
            return cached_data

    alerts = []
    alert_types = [alert_type] if alert_type else [
        "arbitrage", "divergence", "system", "performance"]
    severities = [severity] if severity else ["info", "warning", "critical"]

    # Performance optimization: Generate fewer alerts for faster response
    alert_count = min(8, random.randint(5, 10))  # Reduced from 15 to 10 max
    for i in range(alert_count):
        alert_type_val = random.choice(alert_types)
        severity_val = random.choice(severities)
        status = random.choice(
            ["active", "acknowledged", "in_progress", "resolved"])

        alert = {
            "id": f"alert_{i+1}",
            "type": alert_type_val,
            "severity": severity_val,
            "status": status,
            "title": f"{alert_type_val.title()} Alert: {severity_val.title()} Issue Detected",
            "description": f"Mock {alert_type_val} alert with {severity_val} severity level",
            "created_at": (datetime.datetime.utcnow() - datetime.timedelta(minutes=random.randint(1, 120))).isoformat(),
            "acknowledged_at": (datetime.datetime.utcnow() - datetime.timedelta(minutes=random.randint(1, 60))).isoformat() if status != "active" else None,
            "resolved_at": (datetime.datetime.utcnow() - datetime.timedelta(minutes=random.randint(1, 30))).isoformat() if status == "resolved" else None,
            "priority": 1 if severity_val == "critical" else 2 if severity_val == "warning" else 3,
            "source": f"model_{random.choice(['sabr', 'ssvi', 'ensemble'])}",
            "metadata": {
                "currency": random.choice(["EUR", "GBP", "USD"]),
                "model": random.choice(["SABR", "SSVI", "Ensemble"]),
                "threshold_exceeded": round(random.uniform(0.01, 0.1), 4)
            }
        }
        alerts.append(alert)

    # Sort by priority and creation time
    alerts.sort(key=lambda x: (x["priority"], x["created_at"]), reverse=True)

    # Cache the result
    alert_cache[cache_key] = (alerts, current_time)

    return alerts


def generate_governance_metrics(scenario: str = "normal") -> Dict[str, Any]:
    """Generate mock governance and KPI metrics."""
    current_time = time.time()
    cache_key = f"governance_{scenario}"

    # Check cache
    if cache_key in governance_cache:
        cached_data, cached_time = governance_cache[cache_key]
        if current_time - cached_time < CACHE_TIMEOUT:
            return cached_data

    # Scenario-based multipliers
    multiplier = {"normal": 1.0, "stressed": 1.3,
                  "crisis": 1.8}.get(scenario, 1.0)

    metrics = {
        "overall_health_score": max(0.1, 0.95 - (multiplier - 1.0) * 0.3),
        "arbitrage_violation_rate": round(0.02 * multiplier, 4),
        "model_divergence_rate": round(0.05 * multiplier, 4),
        "system_uptime": max(0.95, 0.999 - (multiplier - 1.0) * 0.02),
        "alert_response_time": round(1.2 * multiplier, 2),
        "kpis": {
            "total_alerts_24h": int(25 * multiplier),
            "critical_alerts_24h": int(3 * multiplier),
            "acknowledged_alerts": int(20 * multiplier),
            "resolved_alerts": int(18 * multiplier),
            "avg_resolution_time": round(15.5 * multiplier, 1),
            "model_calibration_success_rate": max(0.85, 0.98 - (multiplier - 1.0) * 0.1),
            "data_quality_score": max(0.80, 0.95 - (multiplier - 1.0) * 0.08)
        },
        "trends": {
            "alert_volume_trend": "increasing" if multiplier > 1.2 else "stable",
            "violation_trend": "increasing" if multiplier > 1.5 else "decreasing",
            "performance_trend": "declining" if multiplier > 1.3 else "stable"
        },
        "compliance_status": {
            "regulatory_compliance": "compliant" if multiplier < 1.5 else "warning",
            "internal_policy_compliance": "compliant" if multiplier < 1.3 else "review_required",
            "audit_readiness": "ready" if multiplier < 1.2 else "preparation_needed"
        }
    }

    # Cache the result
    governance_cache[cache_key] = (metrics, current_time)

    return metrics


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": time.time()}


@app.get("/api/governance/violations")
async def get_arbitrage_violations(
    scenario: str = Query(
        "normal", description="Market scenario (normal, stressed, crisis)"),
    severity: Optional[str] = Query(
        None, description="Filter by severity (low, medium, high)")
):
    """Get arbitrage violation data for AC1."""
    start_time = time.time()

    violations = generate_mock_arbitrage_violations(scenario)

    if severity:
        violations = [v for v in violations if v["severity"] == severity]

    # Add summary statistics
    summary = {
        "total_violations": len(violations),
        "by_severity": {
            "low": len([v for v in violations if v["severity"] == "low"]),
            "medium": len([v for v in violations if v["severity"] == "medium"]),
            "high": len([v for v in violations if v["severity"] == "high"])
        },
        "by_type": {
            "calendar_arbitrage": len([v for v in violations if v["type"] == "calendar_arbitrage"]),
            "butterfly_arbitrage": len([v for v in violations if v["type"] == "butterfly_arbitrage"])
        }
    }

    processing_time = (time.time() - start_time) * 1000  # Convert to ms

    return {
        "violations": violations,
        "summary": summary,
        "scenario": scenario,
        "processing_time_ms": round(processing_time, 2),
        "timestamp": time.time()
    }


@app.get("/api/governance/alerts")
async def get_alerts(
    alert_type: Optional[str] = Query(
        None, description="Filter by alert type"),
    severity: Optional[str] = Query(None, description="Filter by severity"),
    status: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(50, description="Maximum number of alerts to return")
):
    """Get alert data for AC2 and AC5."""
    start_time = time.time()

    alerts = generate_mock_alerts(alert_type, severity)

    # Apply status filter if specified
    if status:
        alerts = [a for a in alerts if a["status"] == status]

    # Apply limit
    alerts = alerts[:limit]

    # Add alert statistics
    all_alerts = generate_mock_alerts()  # Get all alerts for statistics
    statistics = {
        "total_alerts": len(all_alerts),
        "by_severity": {
            "critical": len([a for a in all_alerts if a["severity"] == "critical"]),
            "warning": len([a for a in all_alerts if a["severity"] == "warning"]),
            "info": len([a for a in all_alerts if a["severity"] == "info"])
        },
        "by_status": {
            "active": len([a for a in all_alerts if a["status"] == "active"]),
            "acknowledged": len([a for a in all_alerts if a["status"] == "acknowledged"]),
            "in_progress": len([a for a in all_alerts if a["status"] == "in_progress"]),
            "resolved": len([a for a in all_alerts if a["status"] == "resolved"])
        },
        "by_type": {
            "arbitrage": len([a for a in all_alerts if a["type"] == "arbitrage"]),
            "divergence": len([a for a in all_alerts if a["type"] == "divergence"]),
            "system": len([a for a in all_alerts if a["type"] == "system"]),
            "performance": len([a for a in all_alerts if a["type"] == "performance"])
        }
    }

    processing_time = (time.time() - start_time) * 1000

    return {
        "alerts": alerts,
        "statistics": statistics,
        "filters_applied": {
            "type": alert_type,
            "severity": severity,
            "status": status,
            "limit": limit
        },
        "processing_time_ms": round(processing_time, 2),
        "timestamp": time.time()
    }


@app.post("/api/governance/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str):
    """Acknowledge an alert for AC4."""
    # Mock alert acknowledgment
    return {
        "alert_id": alert_id,
        "status": "acknowledged",
        "acknowledged_at": datetime.datetime.utcnow().isoformat(),
        "acknowledged_by": "test_user",
        "audit_entry": f"Alert {alert_id} acknowledged by test_user",
        "processing_time_ms": round(random.uniform(50, 150), 2)
    }


@app.get("/api/governance/metrics")
async def get_governance_metrics(
    scenario: str = Query(
        "normal", description="Market scenario (normal, stressed, crisis)")
):
    """Get governance metrics and KPIs for AC3."""
    start_time = time.time()

    metrics = generate_governance_metrics(scenario)

    processing_time = (time.time() - start_time) * 1000

    return {
        "metrics": metrics,
        "scenario": scenario,
        "processing_time_ms": round(processing_time, 2),
        "timestamp": time.time()
    }


@app.get("/api/governance/audit-trail")
async def get_audit_trail(
    limit: int = Query(20, description="Maximum number of audit entries"),
    alert_id: Optional[str] = Query(
        None, description="Filter by specific alert ID")
):
    """Get audit trail data for AC4."""
    start_time = time.time()

    # Generate mock audit trail
    audit_entries = []
    for i in range(limit):
        entry = {
            "id": f"audit_{i+1}",
            "timestamp": (datetime.datetime.utcnow() - datetime.timedelta(minutes=random.randint(1, 1440))).isoformat(),
            "action": random.choice(["alert_created", "alert_acknowledged", "alert_resolved", "status_updated"]),
            "alert_id": alert_id or f"alert_{random.randint(1, 50)}",
            "user": f"user_{random.randint(1, 5)}",
            "details": f"Mock audit entry for testing AC4 requirements",
            "metadata": {
                "ip_address": f"192.168.1.{random.randint(1, 255)}",
                "user_agent": "Test Browser",
                "session_id": f"session_{random.randint(1000, 9999)}"
            }
        }
        audit_entries.append(entry)

    processing_time = (time.time() - start_time) * 1000

    return {
        "audit_entries": audit_entries,
        "total_entries": len(audit_entries),
        "processing_time_ms": round(processing_time, 2),
        "timestamp": time.time()
    }


@app.get("/")
async def root():
    """Root endpoint with governance dashboard info."""
    return {
        "message": "Governance & Alert Dashboard Test Server for Story 4.6",
        "endpoints": {
            "health": "/health",
            "violations": "/api/governance/violations",
            "alerts": "/api/governance/alerts",
            "metrics": "/api/governance/metrics",
            "audit_trail": "/api/governance/audit-trail"
        },
        "usage": "Use /api/governance/alerts?severity=critical&status=active for filtered alerts"
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Governance & Alert Dashboard Test Server for Story 4.6")
    print("📊 Endpoints: http://localhost:8004/api/governance/")
    print("🔧 Test with: curl 'http://localhost:8004/api/governance/alerts?severity=critical'")
    uvicorn.run(app, host="0.0.0.0", port=8004)
