# 🚀 Stockbot AI Dashboard

A comprehensive, AI-powered stock trading dashboard built with FastAPI and React, featuring real-time portfolio analytics, market data, and intelligent chat assistance powered by Groq AI.

## ✨ Features

### 📊 Portfolio Management
- **Real-time Portfolio Tracking**: Monitor your portfolio value, P&L, and performance metrics
- **Position Analytics**: Detailed view of individual stock positions with performance indicators
- **Risk Assessment**: Automated risk analysis and portfolio health monitoring

### 📈 Market Intelligence
- **Live Market Data**: Real-time updates for major indices (S&P 500, NASDAQ, DOW, VIX)
- **Technical Analysis**: AI-powered market sentiment analysis and trend identification
- **Opportunity Scanner**: Automated detection of trading opportunities based on technical indicators

### 🚨 Smart Alerts
- **Intelligent Notifications**: AI-driven alerts for price movements, volume spikes, and technical patterns
- **Severity Classification**: Prioritized alerts based on market impact and risk level
- **Real-time Updates**: Instant notifications for critical market events

### 🤖 AI Chat Assistant
- **Groq AI Integration**: Powered by state-of-the-art language models for financial insights
- **Context-Aware Responses**: AI understands your portfolio context and provides personalized advice
- **Domain Expertise**: Specialized knowledge in volatility analytics and derivatives trading

## 🏗️ Architecture

### Backend (FastAPI)
```
src/
├── api/routers/
│   ├── stockbot.py          # Stockbot API endpoints
│   ├── chat.py              # Groq AI chat integration
│   └── ...                  # Other existing routers
├── services/
│   └── chat/chat_service.py # Groq AI service
└── main.py                  # FastAPI application
```

### Frontend (React + TypeScript)
```
frontend/src/
├── components/
│   ├── StockbotDashboard.tsx    # Main dashboard component
│   ├── ChatInterface.tsx        # AI chat interface
│   └── ...                      # Other UI components
├── services/
│   └── stockbotService.ts       # API service layer
└── contexts/
    └── ChatContext.tsx          # Chat state management
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- Groq API key

### 1. Environment Setup
```bash
# Clone the repository
git clone <your-repo>
cd derived_analytics

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Configure Groq API
```bash
# Edit config/groq.env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama3-70b-8192
GROQ_BASE=https://api.groq.com
```

### 3. Install Frontend Dependencies
```bash
cd frontend
npm install
cd ..
```

### 4. Start Development Servers

#### Option A: Python Script (Cross-platform)
```bash
python start_dev.py
```

#### Option B: Windows Batch File
```bash
start_dev.bat
```

#### Option C: Manual Start
```bash
# Terminal 1: Start FastAPI backend
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Start React frontend
cd frontend
npm run dev
```

### 5. Access the Dashboard
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 📱 Dashboard Tabs

### 🏠 Overview
- Portfolio summary cards
- Market overview with major indices
- Quick action buttons for common tasks

### 💰 Positions
- Detailed view of all portfolio positions
- Real-time P&L calculations
- Performance metrics and trends

### 🚨 Alerts
- Active market alerts and notifications
- Severity-based prioritization
- Click to inject context into AI chat

### 📊 Market
- Live market data for major indices
- VIX volatility index monitoring
- Market sentiment analysis

### 🤖 AI Chat
- Groq AI-powered financial assistant
- Context-aware responses based on portfolio data
- Domain expertise in volatility analytics

## 🔌 API Endpoints

### Stockbot Endpoints
```
GET  /api/stockbot/portfolio     # Portfolio summary
GET  /api/stockbot/positions     # Portfolio positions
GET  /api/stockbot/market        # Market data
GET  /api/stockbot/alerts        # Active alerts
GET  /api/stockbot/stock/{symbol} # Individual stock data
POST /api/stockbot/scan          # Opportunity scanning
GET  /api/stockbot/health        # Service health check
```

### Chat Endpoints
```
POST /api/chat                   # Chat completion
POST /api/chat/stream            # Streaming chat
GET  /api/chat/models            # Available models
GET  /api/chat/health            # Chat service health
```

## 🎯 Key Features in Detail

### AI-Powered Insights
The Stockbot dashboard integrates with Groq AI to provide:
- **Portfolio Analysis**: AI-driven insights into portfolio performance
- **Risk Assessment**: Intelligent risk evaluation and recommendations
- **Market Predictions**: AI-powered market trend analysis
- **Trading Suggestions**: Context-aware trading recommendations

### Real-time Data
- **Live Updates**: Portfolio and market data refresh every 15-60 seconds
- **WebSocket-like Behavior**: Simulated real-time updates via polling
- **Auto-refresh**: Configurable automatic data updates
- **Performance Monitoring**: Real-time latency and performance metrics

### Context Injection
- **Portfolio Context**: AI understands your current positions and performance
- **Market Context**: Real-time market conditions influence AI responses
- **Alert Context**: Click alerts to provide context for AI analysis
- **Historical Context**: AI considers your trading history and preferences

## 🛠️ Customization

### Adding New Data Sources
```python
# In src/api/routers/stockbot.py
@router.get("/stockbot/custom-data")
async def get_custom_data():
    # Implement your custom data source
    return {"data": "your_custom_data"}
```

### Extending the Dashboard
```typescript
// In frontend/src/components/StockbotDashboard.tsx
// Add new tabs, charts, or data visualizations
```

### Custom AI Prompts
```python
# In src/services/chat/chat_service.py
# Modify the system_prompt for different AI behaviors
```

## 🔒 Security & Configuration

### Environment Variables
- **GROQ_API_KEY**: Your Groq API key (required)
- **GROQ_MODEL**: AI model to use (default: llama3-70b-8192)
- **DEBUG**: Enable debug mode (default: false)
- **HOST**: Server host (default: 0.0.0.0)
- **PORT**: Server port (default: 8000)

### API Security
- Rate limiting on API endpoints
- Input validation and sanitization
- Error handling and logging
- Health check endpoints

## 📊 Performance & Monitoring

### Metrics
- **Response Times**: API endpoint performance monitoring
- **Data Freshness**: Real-time data update frequency
- **Error Rates**: Service health and reliability metrics
- **User Engagement**: Dashboard usage analytics

### Optimization
- **Caching**: Intelligent caching for market data
- **Compression**: Optimized data transfer
- **Lazy Loading**: Efficient component rendering
- **Background Updates**: Non-blocking data refresh

## 🚀 Deployment

### Production Setup
```bash
# Build frontend
cd frontend
npm run build

# Start production backend
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
```

### Docker Support
```dockerfile
# Example Dockerfile for production
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🤝 Contributing

### Development Workflow
1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Add tests and documentation
5. Submit a pull request

### Code Standards
- **Python**: Follow PEP 8 guidelines
- **TypeScript**: Use strict type checking
- **React**: Follow functional component patterns
- **Documentation**: Maintain comprehensive docstrings

## 📚 Additional Resources

### Documentation
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [Groq API Documentation](https://console.groq.com/docs)
- [Tailwind CSS Documentation](https://tailwindcss.com/docs)

### Related Projects
- **BMAD-METHOD**: Volatility analytics framework
- **Derived Analytics**: Main analytics platform
- **MCP Integration**: Model Context Protocol support

## 🆘 Support & Troubleshooting

### Common Issues
1. **Groq API Key**: Ensure your API key is valid and has sufficient credits
2. **Port Conflicts**: Check if ports 8000 and 5173 are available
3. **Dependencies**: Ensure all Python and Node.js packages are installed
4. **Virtual Environment**: Activate the virtual environment before running

### Getting Help
- Check the API documentation at `/docs`
- Review the console logs for error messages
- Verify your environment configuration
- Check the health endpoints for service status

---

**🎉 Welcome to the Stockbot AI Dashboard!** 

Transform your trading experience with AI-powered insights, real-time market data, and intelligent portfolio management. The dashboard is designed to provide professional-grade financial analytics in an intuitive, modern interface.

For questions or support, please refer to the documentation or contact the development team.
