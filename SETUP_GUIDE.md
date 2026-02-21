# 🚀 InvestAI - Quick Setup Guide

## ⚡ Quick Start (5 Minutes)

### Step 1: Extract Files
1. Download and extract `stock_investment_app.zip`
2. Open the extracted folder in VS Code

### Step 2: Install Dependencies
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### Step 3: Configure API Keys

Edit `stockapp/settings.py` and update:
```python
FINNHUB_API_KEY = 'your-api-key-here'  # Get free at https://finnhub.io/
```

**Get Free API Key:**
1. Visit https://finnhub.io/
2. Click "Get free API key"
3. Sign up with email
4. Copy your API key
5. Paste it in settings.py

### Step 4: Initialize Database
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 5: Load Stock Data
```bash
python manage.py populate_stocks
```

This command will:
- Fetch real stock data from Finnhub API
- Load 50+ popular US stocks
- Get current prices and historical data
- Create database records

### Step 6: Run Server
```bash
python manage.py runserver
```

### Step 7: Open Browser
Visit: `http://127.0.0.1:8000`

---

## 🎯 Key Features to Explore

### 1. **Market Overview (Home Page)**
   - View trending stocks
   - See top gainers and losers
   - Market summary cards

### 2. **Stock List**
   - Browse all available stocks
   - Search by symbol or name
   - Filter by sector

### 3. **Stock Details**
   - Interactive price charts
   - Historical data
   - AI-powered predictions
   - Technical indicators

### 4. **AI Assistant**
   - Click the robot button (bottom-right)
   - Ask questions about stocks
   - Get investment recommendations

### 5. **Watchlist**
   - Add stocks to track
   - Monitor performance
   - Quick access to favorites

### 6. **Portfolio**
   - Track your investments
   - View profit/loss
   - Portfolio summary

---

## 🔧 Advanced Setup

### Enable Real-Time Updates (Optional)

For WebSocket support, install Redis:

```bash
# Ubuntu/Debian:
sudo apt-get install redis-server

# macOS:
brew install redis

# Windows:
# Download Redis for Windows from GitHub
```

Update `stockapp/settings.py`:
```python
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            "hosts": [("127.0.0.1", 6379)],
        },
    },
}
```

### Train ML Models (Optional)

The app will train models on-demand. For pre-trained models:

```bash
python manage.py train_models
```

### Enable Enhanced AI (Optional)

Add OpenAI API key for better AI responses:

```python
AI_API_KEY = 'your-openai-api-key'
```

---

## 📊 Data Sources

The app uses real data from:
- **Finnhub API**: Real-time stock prices (Free tier: 60 calls/minute)
- **Historical Data**: Automatically fetched and stored
- **ML Predictions**: Generated using trained models

**Important:** With the free Finnhub API key, you get real-time data with a small delay (about 15 minutes). For real-time data, upgrade to a paid plan.

---

## 🛠️ Common Commands

```bash
# Update stock prices
python manage.py update_prices

# Create superuser (for admin panel)
python manage.py createsuperuser

# Run development server
python manage.py runserver

# Reset database (⚠️ Warning: Deletes all data)
python manage.py flush
python manage.py migrate
python manage.py populate_stocks
```

---

## 🐛 Troubleshooting

### Issue: ModuleNotFoundError
**Solution:** Make sure virtual environment is activated and dependencies installed.

### Issue: API key errors
**Solution:** Check your Finnhub API key in `stockapp/settings.py`

### Issue: No stock data
**Solution:** Run `python manage.py populate_stocks` to load initial data

### Issue: Charts not displaying
**Solution:** Clear browser cache and ensure JavaScript is enabled

### Issue: AI predictions not showing
**Solution:** Wait for historical data to load (takes a few minutes)

---

## 📱 Testing the App

### Test Real-Time Data
1. Visit home page
2. Check stock prices updating every 5 seconds
3. View stock details for interactive charts

### Test AI Assistant
1. Click AI Assistant button
2. Type: "What's the outlook for AAPL?"
3. See AI response and recommendations

### Test ML Predictions
1. Go to any stock detail page
2. Scroll to "AI Predictions" section
3. View LSTM and XGBoost predictions

### Test Watchlist
1. Click "Add to Watchlist" on any stock
2. Visit Watchlist page
3. See your tracked stocks

---

## 🎨 Customization

### Change Color Theme
Edit `static/css/style.css`:
```css
:root {
    --primary-blue: #your-color;
    --secondary-blue: #your-color;
    /* ... */
}
```

### Add More Stocks
Edit `stocks/management/commands/populate_stocks.py`:
```python
popular_stocks = [
    'YOUR_STOCK1',
    'YOUR_STOCK2',
    # Add more symbols
]
```

### Customize AI Responses
Edit `ai_assistant/services.py`:
```python
def _process_message(self, message: str, conversation: AIConversation) -> str:
    # Add custom responses
```

---

## 📈 Understanding ML Predictions

### LSTM Predictions
- Deep learning model trained on historical data
- Predicts future prices based on patterns
- Confidence score indicates prediction reliability

### XGBoost Predictions
- Gradient boosting algorithm
- Considers multiple technical indicators
- Feature importance shows what drives predictions

### Consensus
- Combines both models' predictions
- Shows overall trend (Bullish/Bearish/Neutral)
- Higher confidence = more reliable prediction

---

## 🔒 Security Notes

⚠️ **For Production Use:**
- Change `SECRET_KEY` in settings.py
- Set `DEBUG = False`
- Use strong passwords
- Enable HTTPS
- Configure proper database (PostgreSQL)
- Set up firewall rules
- Implement rate limiting
- Add authentication

---

## 📞 Getting Help

### Check Logs
```bash
# View Django logs
python manage.py runserver --verbosity=2

# Check specific errors
python manage.py check
```

### Documentation
- README.md: Full project documentation
- Code comments: Detailed explanations
- Django Docs: https://docs.djangoproject.com/

---

## 🚀 Next Steps

1. ✅ Install and run the app
2. ✅ Load stock data with API key
3. ✅ Explore all features
4. ✅ Test AI assistant
5. ✅ Review ML predictions
6. ✅ Customize for your needs

---

**Happy Investing! 📈💰**

Built with ❤️ using Django, Machine Learning, and Real-Time APIs