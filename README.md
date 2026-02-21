# 🚀 InvestAI - AI-Powered Stock Investment Platform

A comprehensive Django-based stock investing application similar to Groww, featuring real-time market data, advanced machine learning predictions, and an intelligent AI assistant.

## ✨ Features

### 📊 Core Features
- **Real-Time Stock Data**: Live market updates using Finnhub API integration
- **Interactive Charts**: Beautiful, responsive price charts using Chart.js
- **Watchlist & Portfolio**: Track your favorite stocks and manage investments
- **Market Overview**: Top gainers, losers, and market summaries

### 🤖 AI & Machine Learning
- **LSTM Neural Networks**: Deep learning models for stock price prediction
- **XGBoost Predictions**: Gradient boosting for trend analysis
- **Isolation Forest**: Anomaly detection for market risk assessment
- **K-Means Clustering**: Stock categorization and pattern recognition
- **AI Assistant**: Intelligent chat interface for investment guidance

### 🎨 Design
- **3D Blue Theme**: Modern, professional color scheme
- **Lively Animated Background**: Dynamic gradient blobs and animations
- **Glass Morphism**: Frosted glass effects for cards and components
- **Responsive Design**: Mobile-friendly interface
- **Dark Mode Optimized**: Perfect for extended trading sessions

## 🛠️ Technology Stack

### Backend
- **Django 4.2**: Web framework
- **Django REST Framework**: API development
- **TensorFlow 2.15**: Deep learning (LSTM)
- **XGBoost**: Gradient boosting
- **Scikit-learn**: Machine learning utilities
- **Pandas & NumPy**: Data processing

### Frontend
- **Bootstrap 5**: UI framework
- **Chart.js 4.4**: Data visualization
- **Font Awesome 6**: Icons
- **Custom CSS**: 3D effects and animations

### APIs
- **Finnhub API**: Real-time stock data
- **Alpha Vantage**: Additional market data (optional)

## 📋 Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Virtual environment (recommended)
- Finnhub API key (get free at https://finnhub.io/)

## 🔧 Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd stock-investment-app
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

Edit `stockapp/settings.py` and update your API keys:

```python
FINNHUB_API_KEY = 'your-finnhub-api-key'
ALPHA_VANTAGE_API_KEY = 'your-alpha-vantage-api-key'
AI_API_KEY = 'your-openai-api-key'  # Optional
```

### 5. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

### 7. Load Initial Data (Optional)

```bash
python manage.py populate_stocks
```

### 8. Run Development Server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000` in your browser.

## 📁 Project Structure

```
stock-investment-app/
├── stockapp/                 # Main Django project
│   ├── settings.py          # Project settings
│   ├── urls.py              # Main URL configuration
│   └── wsgi.py              # WSGI configuration
├── stocks/                  # Stock management app
│   ├── models.py            # Stock data models
│   ├── views.py             # View functions
│   ├── services.py          # API integration services
│   ├── ml_models.py         # Machine learning models
│   └── templates/           # Stock-related templates
├── predictions/             # ML predictions app
│   ├── models.py            # Prediction models
│   └── ml_models.py         # ML algorithms
├── ai_assistant/            # AI assistant app
│   ├── models.py            # Chat and recommendation models
│   └── services.py          # AI services
├── charts/                  # Chart generation app
├── templates/               # Base templates
│   └── base.html            # Main template
├── static/                  # Static files
│   ├── css/                 # Stylesheets
│   ├── js/                  # JavaScript files
│   └── images/              # Images and icons
├── models/                  # Trained ML models
├── media/                   # User uploads
├── manage.py                # Django management script
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🚀 Usage

### Viewing Stocks
1. Navigate to the home page to see market overview
2. Visit the stock list to browse all available stocks
3. Click on any stock to view detailed information and charts

### Managing Watchlist
1. Log in to your account
2. Visit any stock detail page
3. Click "Add to Watchlist" to track the stock
4. View your watchlist from the navigation menu

### Managing Portfolio
1. Add stocks to your portfolio from the stock list
2. Track your investments and performance
3. View profit/loss calculations

### Using AI Assistant
1. Click the AI Assistant button in the bottom right
2. Ask questions about stocks, market trends, or investment advice
3. Get personalized recommendations based on ML predictions

### ML Predictions
1. Visit any stock detail page
2. Scroll to the "AI Predictions" section
3. View LSTM and XGBoost predictions
4. Check consensus and confidence scores

## 🔄 API Endpoints

### Stock Data
- `GET /api/stocks/` - List all stocks
- `GET /api/stocks/{symbol}/` - Get stock details
- `GET /api/stocks/{symbol}/historical/` - Get historical data
- `GET /api/stocks/{symbol}/predictions/` - Get ML predictions

### User Data
- `GET /api/watchlist/` - Get user's watchlist
- `POST /api/watchlist/` - Add to watchlist
- `DELETE /api/watchlist/{symbol}/` - Remove from watchlist
- `GET /api/portfolio/` - Get user's portfolio
- `POST /api/portfolio/` - Add to portfolio

### Market Data
- `GET /api/market/summary/` - Get market summary
- `GET /api/market/gainers/` - Get top gainers
- `GET /api/market/losers/` - Get top losers

## 🤖 Machine Learning Models

### LSTM (Long Short-Term Memory)
- **Purpose**: Stock price prediction
- **Input**: Historical prices, volume, technical indicators
- **Output**: Future price predictions
- **Training**: Uses 60-day sequences

### XGBoost
- **Purpose**: Trend analysis and price prediction
- **Input**: Technical indicators, market features
- **Output**: Predicted prices and feature importance
- **Advantage**: Fast training and good interpretability

### Isolation Forest
- **Purpose**: Anomaly detection
- **Input**: Stock price and volume data
- **Output**: Anomaly scores and classifications
- **Use**: Risk assessment and unusual pattern detection

### K-Means Clustering
- **Purpose**: Stock categorization
- **Input**: Stock features and performance metrics
- **Output**: Cluster assignments
- **Use**: Portfolio diversification and grouping

## 🔑 API Keys Setup

### Finnhub API (Required)
1. Visit https://finnhub.io/
2. Sign up for a free account
3. Get your API key from the dashboard
4. Add to `stockapp/settings.py`

### Alpha Vantage API (Optional)
1. Visit https://www.alphavantage.co/
2. Get a free API key
3. Add to settings for additional data sources

### OpenAI API (Optional for AI Assistant)
1. Visit https://openai.com/
2. Get an API key
3. Add to settings for enhanced AI features

## 📊 Data Sources

The application uses real-time data from:
- **Finnhub API**: Primary source for stock data
- **Historical Data**: Stored in database for ML training
- **Market Indices**: S&P 500, NASDAQ, etc.

## 🧪 Testing

```bash
# Run tests
python manage.py test

# Run specific app tests
python manage.py test stocks
python manage.py test predictions
```

## 🚢 Deployment

### Production Checklist
- [ ] Update `DEBUG = False` in settings
- [ ] Set strong `SECRET_KEY`
- [ ] Configure allowed hosts
- [ ] Set up production database (PostgreSQL recommended)
- [ ] Configure static files serving
- [ ] Set up SSL/HTTPS
- [ ] Configure Celery for background tasks
- [ ] Set up Redis for caching
- [ ] Configure WebSocket server
- [ ] Set up monitoring and logging

### Deployment Platforms
- **Heroku**: Easy Django deployment
- **AWS Elastic Beanstalk**: Scalable option
- **DigitalOcean**: Affordable VPS hosting
- **Railway**: Modern deployment platform

## 📝 License

This project is for educational purposes. Please ensure compliance with API terms of service and financial regulations in your jurisdiction.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## ⚠️ Disclaimer

This application is for educational purposes only. Stock market investments carry risks. Always do your own research and consult with financial advisors before making investment decisions.

## 📞 Support

For issues or questions:
- Open an issue on GitHub
- Check the documentation
- Review the code comments

## 🎯 Roadmap

- [ ] Enhanced AI chatbot with natural language processing
- [ ] More technical indicators
- [ ] Sentiment analysis from news and social media
- [ ] Portfolio optimization algorithms
- [ ] Mobile app (React Native/Flutter)
- [ ] Advanced charting features
- [ ] Backtesting framework
- [ ] Paper trading mode
- [ ] Multi-language support

---

**Built with ❤️ using Django and Machine Learning**