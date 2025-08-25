# Broker Vol Analytics Demo System

A sophisticated, multi-model volatility calibration and ensemble blending system for interest rate derivatives.

## 🏗️ Architecture Overview

The system implements a **champion-challenger** architecture with SABR and SSVI models, ensemble blending, and comprehensive governance:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Quote Input  │    │  SABR Model     │    │  SSVI Model     │
│   (Mock Data)  │───▶│  Calibration    │───▶│  Calibration    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                       │
                                ▼                       ▼
                       ┌─────────────────────────────────────┐
                       │      Ensemble Blending              │
                       │  • Weighted Model Combination      │
                       │  • Divergence Detection            │
                       │  • Node Publication                │
                       └─────────────────────────────────────┘
                                │
                                ▼
                       ┌─────────────────────────────────────┐
                       │      Governance & Monitoring        │
                       │  • Calendar Arbitrage Scanner      │
                       │  • Confidence Scoring              │
                       │  • Alert System                    │
                       └─────────────────────────────────────┘
```

## 🚀 Key Features

### **Multi-Model Calibration**
- **SABR Model**: Hagan normal approximation with multi-start optimization
- **SSVI Model**: Gatheral's SSVI formulation with arbitrage constraints
- **Composite Scoring**: RMSE + arbitrage + jump penalties + calendar penalties

### **Ensemble Blending**
- **Smart Weighting**: Softmax temperature-based model combination
- **Divergence Detection**: Automatic alerting for model disagreements
- **Node Publishing**: Standardized delta nodes (10D, 25D, 50D, 75D, 90D)

### **Governance & Monitoring**
- **Calendar Arbitrage Scanner**: Total variance monotonicity checks
- **Confidence Scoring**: Multi-factor confidence assessment
- **Alert System**: Real-time monitoring and escalation

### **Advanced Configuration**
- **Environment-Based**: Comprehensive configuration via environment variables
- **Validation**: Startup configuration validation
- **Health Checks**: Deep health monitoring endpoints

## 📦 Installation & Setup

### 1. Install Dependencies
```bash
pip install -r requirements_broker_vol.txt
```

### 2. Environment Configuration
Copy the environment template and configure:
```bash
cp env_broker_vol_analytics.env .env
# Edit .env with your settings
```

### 3. Database Setup
Run the migrations to create the required tables:
```bash
# The system will automatically create tables on first run
# Or manually run migrations:
sqlite3 data/workbench.sqlite < migrations/20250821_02_enhancements.sql
sqlite3 data/workbench.sqlite < migrations/20250821_03_ensemble_nodes.sql
```

### 4. Start the Application
```bash
python -m src.main
```

## 🔧 Configuration

### Core Settings
```bash
# Database
DB_PATH=./data/workbench.sqlite

# Random seed for reproducibility
RNG_SEED=12345

# Currencies, Expiries, Tenors
CURRENCIES=EUR,GBP,USD
EXPIRIES=1M,3M,6M,1Y
TENORS=2Y,5Y,10Y,30Y
```

### SABR Configuration
```bash
SABR_LAMBDA_SMOOTH=0.05      # Smoothness penalty weight
SABR_LAMBDA_JUMP=0.02        # Jump penalty weight
SABR_MULTI_START=4           # Multi-start optimization attempts
SABR_ARB_TOL=0.0005          # Arbitrage tolerance
```

### Ensemble Configuration
```bash
ENSEMBLE_METHOD=softmax       # Weighting method
ENSEMBLE_SOFTMAX_TEMP=0.06    # Temperature for softmax
ENSEMBLE_DOMINANCE_CAP=0.80   # Maximum model dominance
PUBLISH_ENSEMBLE_NODES=true   # Enable node publishing
```

## 📊 API Endpoints

### Health & Monitoring
- `GET /api/health` - Basic health check
- `GET /api/health/deep` - Deep pipeline health check
- `GET /api/health/config` - Configuration validation

### Ensemble Data
- `GET /api/ensemble/bucket` - Get ensemble data for specific bucket
- `GET /api/ensemble/latest` - Latest ensemble results
- `GET /api/ensemble/divergence` - Model divergence alerts
- `GET /api/ensemble/status` - System status and configuration

### Scheduler Status
- `GET /api/scheduler/status` - Background job status

## 🔄 Background Jobs

The system runs several background jobs automatically:

### **Calibration Cycle** (Every 2 minutes)
- SABR calibration for all buckets
- SSVI calibration for all buckets
- Champion determination via composite scoring

### **Calendar Arbitrage Scan** (Every 7 minutes)
- Total variance monotonicity checks
- Cross-maturity arbitrage detection
- Violation flagging and alerting

### **Ensemble Blending** (Every 5 minutes)
- Model weight calculation
- Blended node computation
- Divergence detection and alerting

## 📈 Data Model

### Core Tables
- **`quotes`**: Raw volatility quotes
- **`smile_run`**: Model calibration results
- **`smile_nodes`**: Published volatility nodes
- **`smile_alerts`**: System alerts and notifications

### Advanced Tables
- **`smile_ensemble`**: Ensemble blending results
- **`smile_ensemble_nodes`**: Published blended nodes
- **`calendar_arb_flags`**: Calendar arbitrage violations

## 🧪 Testing & Validation

### Configuration Validation
The system validates configuration on startup:
- Environment variable presence
- Database connectivity
- Required table existence
- Parameter bounds validation

### Health Monitoring
Deep health checks validate:
- Database connectivity and schema
- Recent data freshness
- Pipeline operational status
- Configuration validity

## 🚨 Alert System

### Alert Types
- **`CHAMPION_FLIP`**: Model champion changes
- **`MODEL_DIVERGENCE`**: Significant model disagreements
- **`CALENDAR_ARB`**: Calendar arbitrage violations

### Severity Levels
- **`info`**: Informational alerts
- **`warn`**: Warning conditions
- **`major`**: Critical issues requiring attention

## 🔍 Monitoring & Debugging

### Logging
The system provides comprehensive logging:
- Calibration process details
- Ensemble blending decisions
- Alert generation
- Error conditions

### Metrics
Key performance indicators:
- Calibration success rates
- Model divergence levels
- Alert frequency and severity
- Data freshness metrics

## 🚀 Production Deployment

### Environment Setup
1. Configure production environment variables
2. Set up production database
3. Configure monitoring and alerting
4. Set up log aggregation

### Scaling Considerations
- Database connection pooling
- Background job queuing
- API rate limiting
- Caching strategies

## 🔮 Future Enhancements

### Planned Features
- **Real-time Quote Feeds**: Replace mock data with live feeds
- **Advanced Models**: Additional volatility models
- **Machine Learning**: ML-based ensemble weighting
- **Real-time Streaming**: WebSocket-based updates

### Integration Points
- **Risk Systems**: Integration with risk management platforms
- **Trading Systems**: Real-time trading system feeds
- **Compliance**: Regulatory reporting and monitoring

## 📚 Documentation

- **Methodology**: See `docs/docs_methodology_*.md` files
- **API Reference**: Auto-generated at `/docs` endpoint
- **Configuration**: Environment variable reference in `.env` file
- **Database Schema**: Migration files in `migrations/` directory

## 🤝 Contributing

1. Follow the existing code structure
2. Add comprehensive tests for new features
3. Update documentation for API changes
4. Follow the established naming conventions

## 📄 License

This system is for internal demonstration purposes only. Not for investment advice.

---

**Note**: This is a demonstration system with synthetic data. For production use, replace mock components with real data feeds and integrate with existing infrastructure.
