# 🚀 Deployment Guide

This document provides comprehensive guidance for deploying the Broker Vol Richness Workbench using the implemented CI/CD pipeline.

## 📋 Quick Start

### Prerequisites
- Kubernetes cluster access
- Docker registry access (GitHub Container Registry)
- kubectl configured
- GitHub repository secrets configured

### 1. Make Scripts Executable
```bash
./scripts/make_executable.sh
```

### 2. Deploy to Staging (Automatic)
Push to `main` branch triggers automatic staging deployment:
```bash
git push origin main
```

### 3. Deploy to Production (Manual)
Use GitHub Actions workflow dispatch:
1. Go to Actions → "Deploy to Production"
2. Select deployment strategy (blue-green or canary)
3. Choose target slot (auto/blue/green)
4. Run workflow

## 🏗️ Architecture Overview

### Environments
| Environment | Purpose | URL | Trigger |
|-------------|---------|-----|---------|
| **Staging** | Integration & QA | staging.broker-vol.example.com | Auto on main push |
| **Production** | End users | app.broker-vol.example.com | Manual approval |

### Deployment Strategies

#### Blue-Green (Default)
- **Zero downtime** deployments
- **Instant rollback** capability
- **Resource overhead** (2x during deployment)

#### Canary (Progressive)
- **Gradual traffic shift** (10% → 25% → 50% → 100%)
- **Automated quality gates** with Prometheus metrics
- **Automatic rollback** on failure

## 🔧 Configuration

### Required GitHub Secrets

#### Staging
```bash
KUBE_CONFIG_STAGING          # Base64 encoded kubeconfig
STAGING_DATABASE_URL         # Database connection string
STAGING_SECRET_KEY          # Application secret key
GROQ_API_KEY               # AI service API key
```

#### Production
```bash
KUBE_CONFIG_PROD            # Base64 encoded kubeconfig
PROD_DATABASE_URL           # Production database URL
PROD_SECRET_KEY            # Production secret key
GROQ_API_KEY              # AI service API key
```

### Environment Variables

#### Feature Flags
```yaml
CAL_ARB_ENABLED: "true"        # Enable calendar extension
CAL_ARB_MODE: "flag"           # flag|repair|shadow
CAL_ARB_ADOPT_REPAIRED: "false" # Use repaired values
CAL_ARB_W_CALENDAR: "0.0"      # Scoring weight
```

#### Performance Tuning
```yaml
FASTAPI_WORKERS: "4"           # API workers
DB_POOL_SIZE: "20"            # Connection pool
REQUEST_TIMEOUT: "30"         # Request timeout
```

## 🚀 Deployment Workflows

### Staging Deployment
**Trigger**: Push to `main` branch
**Strategy**: Rolling update
**Duration**: ~5-10 minutes

```mermaid
graph LR
    A[Push to main] --> B[CI Tests]
    B --> C[Build Images]
    C --> D[Deploy Staging]
    D --> E[Health Check]
    E --> F[Integration Tests]
    F --> G[Ready for Prod]
```

### Production Deployment (Blue-Green)
**Trigger**: Manual workflow dispatch
**Strategy**: Blue-green switch
**Duration**: ~10-15 minutes

```mermaid
graph LR
    A[Manual Trigger] --> B[Pre-flight Checks]
    B --> C[Deploy to Inactive Slot]
    C --> D[Health Check]
    D --> E[Smoke Tests]
    E --> F[Traffic Switch]
    F --> G[Validation]
    G --> H[Cleanup]
```

### Production Deployment (Canary)
**Trigger**: Manual workflow dispatch
**Strategy**: Progressive rollout
**Duration**: ~30-45 minutes

```mermaid
graph LR
    A[Manual Trigger] --> B[Deploy Canary]
    B --> C[10% Traffic]
    C --> D[Analysis]
    D --> E[25% Traffic]
    E --> F[Analysis]
    F --> G[50% Traffic]
    G --> H[Analysis]
    H --> I[100% Traffic]
```

## 📊 Monitoring & Observability

### Health Endpoints
- **Application**: `/api/health`
- **Calendar**: `/api/calendar/status`
- **Metrics**: `/metrics` (internal only)

### Quality Gates (Canary)
- **Success Rate**: > 99%
- **P95 Latency**: < 500ms
- **P99 Latency**: < 1s
- **Error Rate**: < 1%
- **Memory Usage**: < 80%
- **Calendar Violations**: < 1%

### Alerts
- Health check failures
- High error rates
- Memory/CPU limits
- Calendar violation spikes

## 🛠️ Manual Operations

### Promote Blue-Green
```bash
./scripts/promote_blue_green.sh backend green broker-vol-prod
./scripts/promote_blue_green.sh frontend green broker-vol-prod
```

### Rollback Deployment
```bash
./scripts/rollback_blue_green.sh backend broker-vol-prod
```

### Render Deployment Manifests
```bash
./scripts/render_version.sh \
  ghcr.io/org/backend:v1.0.0 \
  ghcr.io/org/frontend:v1.0.0 \
  ./rendered
```

### Database Migration
```bash
kubectl apply -f infra/k8s/migration-job.yaml -n broker-vol-prod
kubectl wait --for=condition=complete job/db-migration-${GIT_SHA} --timeout=300s
```

## 🔒 Security

### Container Security
- **Non-root user** (UID 1000/1001)
- **Read-only filesystem** where possible
- **Security contexts** enforced
- **Resource limits** configured

### Network Security
- **HTTPS only** in production
- **CORS restrictions** by environment
- **Rate limiting** configured
- **Internal metrics** endpoint protected

### Secret Management
- **Kubernetes secrets** for sensitive data
- **No secrets in code** or images
- **Rotation procedures** documented

## 🚨 Troubleshooting

### Common Issues

#### Deployment Stuck
```bash
# Check rollout status
kubectl rollout status deployment/backend-green -n broker-vol-prod

# Check pod logs
kubectl logs -l app=backend,slot=green -n broker-vol-prod --tail=100

# Describe pods for events
kubectl describe pods -l app=backend,slot=green -n broker-vol-prod
```

#### Health Check Failures
```bash
# Port forward for direct testing
kubectl port-forward deployment/backend-green 8080:8000 -n broker-vol-prod

# Test health endpoint
curl -v http://localhost:8080/api/health
```

#### Image Pull Issues
```bash
# Check image pull secret
kubectl get secret ghcr-secret -n broker-vol-prod -o yaml

# Verify image exists
docker manifest inspect ghcr.io/org/backend:tag
```

### Emergency Procedures

#### Immediate Rollback
```bash
# Quick rollback via script
./scripts/rollback_blue_green.sh backend broker-vol-prod

# Manual service update (fastest)
kubectl patch service backend-service -n broker-vol-prod \
  --type='merge' -p='{"spec":{"selector":{"slot":"blue"}}}'
```

#### Scale to Zero (Emergency Stop)
```bash
kubectl scale deployment backend-green --replicas=0 -n broker-vol-prod
kubectl scale deployment frontend-green --replicas=0 -n broker-vol-prod
```

## 📈 Performance Optimization

### Resource Sizing
```yaml
# Backend (per replica)
requests:
  memory: "256Mi"
  cpu: "200m"
limits:
  memory: "512Mi"
  cpu: "500m"

# Frontend (per replica)
requests:
  memory: "64Mi"
  cpu: "50m"
limits:
  memory: "128Mi"
  cpu: "200m"
```

### Scaling Guidelines
- **Staging**: 2 backend, 1 frontend
- **Production**: 3+ backend, 2+ frontend
- **Auto-scaling**: HPA based on CPU/memory

### Database Optimization
- **Connection pooling**: 20 connections
- **Query timeout**: 30 seconds
- **WAL mode**: Enabled for SQLite
- **Backup schedule**: Daily automated

## 🔄 Maintenance

### Regular Tasks
- **Weekly**: Review deployment metrics
- **Monthly**: Update base images
- **Quarterly**: Security audit
- **As needed**: Scale based on usage

### Update Procedures
1. **Dependencies**: Update requirements.txt
2. **Base Images**: Update Dockerfile FROM statements
3. **Configuration**: Update ConfigMaps
4. **Testing**: Validate in staging
5. **Production**: Deploy via workflow

## 📚 Additional Resources

- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Argo Rollouts Guide](https://argoproj.github.io/argo-rollouts/)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [Prometheus Monitoring](https://prometheus.io/docs/)

---

**Need Help?** Contact the DevOps team or check the troubleshooting section above.
