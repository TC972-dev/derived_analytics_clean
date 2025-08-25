# Groq Chat Integration for Derived Analytics

This document describes the integration of Groq's AI chat capabilities into your Derived Analytics platform, providing intelligent assistance for volatility analytics and financial modeling.

## 🚀 Quick Start

### 1. Install Dependencies
```bash
# Backend dependencies
pip install -r requirements.txt

# Frontend dependencies (if not already installed)
cd frontend
npm install
```

### 2. Configure Groq API Key
Your API key is already configured in `config/groq.env`:
- **API Key**: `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`
- **Model**: `llama3-70b-8192` (Llama 3.1 70B)
- **Base URL**: `https://api.groq.com`

### 3. Test the Integration
```bash
# Run the setup script to verify everything works
python setup_groq.py
```

### 4. Start the Application
```bash
# Terminal 1: Start backend
python src/main.py

# Terminal 2: Start frontend
cd frontend
npm run dev
```

### 5. Access the Chat
Navigate to your application and click the **"AI Chat"** tab in the navigation.

## 🏗️ Architecture

### Backend Components
- **`src/services/chat/chat_service.py`**: Core Groq integration service
- **`src/api/routers/chat.py`**: FastAPI endpoints for chat functionality
- **`src/config/config_loader.py`**: Configuration management

### Frontend Components
- **`frontend/src/contexts/ChatContext.tsx`**: React context for chat state
- **`frontend/src/components/ChatInterface.tsx`**: Main chat UI component
- **`frontend/src/components/DomainContextProvider.tsx`**: Context injection management
- **`frontend/src/components/ChatDemo.tsx`**: Demo page with heatmap integration

### API Endpoints
- **`POST /api/chat`**: Non-streaming chat completion
- **`POST /api/chat/stream`**: Streaming chat completion
- **`GET /api/chat/models`**: List available Groq models
- **`GET /api/chat/health`**: Health check for chat service

## 🎯 Features

### 1. **Domain-Specific AI Assistant**
- Specialized in volatility analytics and smile calibration
- Knowledge of SABR vs SSVI models
- Understanding of ATM, skew, curvature metrics

### 2. **Context-Aware Responses**
- Inject domain context from heatmap selections
- Currency, metric, expiry, tenor information
- Z-score and confidence levels
- Reason for selection

### 3. **Streaming Responses**
- Real-time chat experience
- Progressive text display
- Error handling and recovery

### 4. **Integration with Existing UI**
- Seamless integration with your current dashboard
- Consistent with shadcn/ui design system
- Responsive design for all screen sizes

## 🔧 Configuration

### Environment Variables
```bash
# Required
GROQ_API_KEY=your_api_key_here

# Optional
GROQ_MODEL=llama3-70b-8192
GROQ_BASE=https://api.groq.com
DEBUG=false
HOST=0.0.0.0
PORT=8000
```

### Model Options
- **`llama3-70b-8192`**: High-performance 70B parameter model (default)
- **`llama3-8b-8192`**: Fast 8B parameter model
- **`mixtral-8x7b-32768`**: High-quality mixture of experts model

## 📱 Usage Examples

### Basic Chat
```
User: "What is the difference between SABR and SSVI models?"
Assistant: "SABR (Stochastic Alpha Beta Rho) is a stable ATM-anchored model ideal for risk management, while SSVI (Surface SABR Volatility Interpolation) provides arbitrage-free curvature better suited for pricing..."
```

### Context-Aware Chat
1. **Select a heatmap cell** (e.g., EUR SKEW 1Mx2Y)
2. **Ask contextual questions**:
   - "Why is this bucket showing high confidence?"
   - "What factors explain this z-score?"
   - "How should I interpret this skew pattern?"

### Domain-Specific Questions
- "When should I use SABR vs SSVI?"
- "How do I interpret 25RR and 25BF metrics?"
- "What's the champion-challenger approach?"

## 🛡️ Security & Best Practices

### API Key Security
- ✅ API key stored server-side only
- ✅ Never exposed to frontend
- ✅ Environment-based configuration
- ✅ Secure configuration loading

### Rate Limiting
- Built-in token limits (configurable)
- Response streaming to manage long conversations
- Error handling for API failures

### Data Privacy
- No conversation logging by default
- Optional audit trail for compliance
- Configurable data retention policies

## 🔍 Troubleshooting

### Common Issues

#### 1. **"GROQ_API_KEY not found" Error**
```bash
# Check if config file exists
ls -la config/groq.env

# Verify API key is set
cat config/groq.env | grep GROQ_API_KEY
```

#### 2. **Connection Timeout**
- Check internet connectivity
- Verify Groq service status
- Check firewall settings

#### 3. **Model Not Available**
- Verify model name in configuration
- Check Groq model availability
- Update to supported model

#### 4. **Frontend Not Loading**
```bash
# Check backend is running
curl http://localhost:8000/api/chat/health

# Check frontend dependencies
cd frontend
npm install
```

### Debug Mode
Enable debug mode for detailed logging:
```bash
# Set debug environment variable
export DEBUG=true

# Or update config/groq.env
DEBUG=true
```

## 📊 Performance Monitoring

### Metrics to Track
- Response latency
- Token usage per request
- Error rates
- User engagement

### Health Checks
```bash
# Check chat service health
curl http://localhost:8000/api/chat/health

# Expected response:
{
  "status": "healthy",
  "service": "chat",
  "provider": "groq",
  "model": "llama3-70b-8192",
  "test_response": "Hello! I'm your volatility analytics assistant..."
}
```

## 🚀 Future Enhancements

### Phase 2 Features
- **Conversation History**: Persistent chat sessions
- **Advanced Context**: Multi-bucket analysis
- **Model Switching**: Dynamic model selection
- **Function Calling**: Integration with analytics tools

### Phase 3 Features
- **Multi-Modal**: Support for charts and data
- **Collaborative Chat**: Team chat rooms
- **Custom Training**: Domain-specific fine-tuning
- **Advanced Analytics**: Automated insights generation

## 📚 Additional Resources

### Groq Documentation
- [Groq API Reference](https://console.groq.com/docs)
- [Model Comparison](https://console.groq.com/docs/models)
- [Best Practices](https://console.groq.com/docs/guides)

### Volatility Analytics
- SABR Model: Stochastic Alpha Beta Rho
- SSVI Model: Surface SABR Volatility Interpolation
- Smile Calibration: ATM, 25RR, 25BF metrics

### Support
- **Backend Issues**: Check FastAPI logs
- **Frontend Issues**: Check browser console
- **API Issues**: Verify Groq service status
- **Configuration**: Run `python setup_groq.py`

---

**🎉 Your Groq integration is ready!** 

Navigate to the "AI Chat" tab in your application to start using the intelligent volatility analytics assistant.
