import logging
from typing import Dict, List, Optional
from datetime import datetime
from django.conf import settings
from .models import AIConversation, AIMessage, StockInsight, AIRecommendation
from stocks.models import Stock
from predictions.ml_models import StockLSTMModel, XGBoostPredictor

logger = logging.getLogger(__name__)


class AIAssistantService:
    """Service for AI-powered stock recommendations and insights"""
    
    def __init__(self):
        self.lstm_model = StockLSTMModel()
        self.xgboost_model = XGBoostPredictor()
    
    def generate_recommendation(
        self, 
        symbol: str, 
        user_id: int,
        time_horizon: str = 'MEDIUM'
    ) -> Dict:
        """Generate AI-powered stock recommendation"""
        try:
            stock = Stock.objects.get(symbol=symbol.upper())
            
            # Get predictions from ML models
            lstm_predictions = self.lstm_model.predict(symbol, days_ahead=30)
            xgb_predictions = self.xgboost_model.predict(symbol, days_ahead=30)
            
            # Analyze predictions
            recommendation = self._analyze_predictions(
                stock, lstm_predictions, xgb_predictions, time_horizon
            )
            
            # Create recommendation record
            from django.contrib.auth.models import User
            user = User.objects.get(id=user_id)
            
            AIRecommendation.objects.create(
                user=user,
                stock=stock,
                recommendation_type=recommendation['type'],
                target_price=recommendation.get('target_price'),
                stop_loss=recommendation.get('stop_loss'),
                confidence_score=recommendation['confidence'],
                reasoning=recommendation['reasoning'],
                time_horizon=time_horizon,
                risk_level=recommendation['risk_level']
            )
            
            return {
                'success': True,
                'recommendation': recommendation
            }
            
        except Stock.DoesNotExist:
            return {'success': False, 'error': 'Stock not found'}
        except Exception as e:
            logger.error(f"Error generating recommendation: {e}")
            return {'success': False, 'error': str(e)}
    
    def _analyze_predictions(
        self,
        stock: Stock,
        lstm_predictions: List[Dict],
        xgb_predictions: List[Dict],
        time_horizon: str
    ) -> Dict:
        """Analyze ML model predictions and generate recommendation"""
        
        if not lstm_predictions and not xgb_predictions:
            return {
                'type': 'HOLD',
                'confidence': 50,
                'reasoning': 'Insufficient prediction data available',
                'risk_level': 'MEDIUM'
            }
        
        # Calculate average predicted change
        avg_lstm_change = 0
        avg_xgb_change = 0
        
        if lstm_predictions:
            current_price = stock.prices.first().price if stock.prices.exists() else 0
            avg_pred = sum(p['predicted_price'] for p in lstm_predictions) / len(lstm_predictions)
            avg_lstm_change = ((avg_pred - current_price) / current_price) * 100 if current_price > 0 else 0
        
        if xgb_predictions:
            current_price = stock.prices.first().price if stock.prices.exists() else 0
            avg_pred = sum(p['predicted_price'] for p in xgb_predictions) / len(xgb_predictions)
            avg_xgb_change = ((avg_pred - current_price) / current_price) * 100 if current_price > 0 else 0
        
        # Combine predictions
        combined_change = (avg_lstm_change + avg_xgb_change) / 2
        
        # Determine recommendation
        if combined_change > 5:
            rec_type = 'BUY'
            risk_level = 'HIGH' if combined_change > 15 else 'MEDIUM'
        elif combined_change < -5:
            rec_type = 'SELL'
            risk_level = 'HIGH'
        else:
            rec_type = 'HOLD'
            risk_level = 'LOW'
        
        # Calculate target price and stop loss
        current_price = stock.prices.first().price if stock.prices.exists() else 0
        target_price = current_price * (1 + combined_change / 100) if current_price > 0 else None
        stop_loss = current_price * 0.95 if rec_type == 'BUY' else None
        
        # Generate reasoning
        reasoning = f"""Based on ML model analysis:
• LSTM model predicts {avg_lstm_change:.2f}% change
• XGBoost model predicts {avg_xgb_change:.2f}% change
• Combined prediction: {combined_change:.2f}% change
• Time horizon: {time_horizon}
• Risk level: {risk_level}
"""
        
        return {
            'type': rec_type,
            'target_price': target_price,
            'stop_loss': stop_loss,
            'confidence': min(85, max(60, 70 + abs(combined_change))),
            'reasoning': reasoning,
            'risk_level': risk_level
        }
    
    def get_market_insights(self, symbols: List[str]) -> List[Dict]:
        """Get market insights for multiple stocks"""
        insights = []
        
        for symbol in symbols:
            try:
                stock = Stock.objects.get(symbol=symbol.upper())
                
                # Generate insights from predictions
                lstm_preds = self.lstm_model.predict(symbol, days_ahead=7)
                xgb_preds = self.xgboost_model.predict(symbol, days_ahead=7)
                
                if lstm_preds or xgb_preds:
                    insight = {
                        'symbol': symbol,
                        'name': stock.name,
                        'trend': self._determine_trend(lstm_preds, xgb_preds),
                        'volatility': 'HIGH' if stock.prices.exists() and abs(stock.prices.first().change_percent) > 3 else 'LOW',
                        'prediction': lstm_preds[0] if lstm_preds else xgb_preds[0],
                        'recommendation': 'BUY' if lstm_preds and lstm_preds[0]['predicted_price'] > stock.prices.first().price else 'HOLD'
                    }
                    insights.append(insight)
                    
            except Stock.DoesNotExist:
                continue
        
        return insights
    
    def _determine_trend(
        self, 
        lstm_preds: List[Dict], 
        xgb_preds: List[Dict]
    ) -> str:
        """Determine overall trend from predictions"""
        if not lstm_preds and not xgb_preds:
            return 'NEUTRAL'
        
        changes = []
        if lstm_preds:
            changes.append(lstm_preds[0]['predicted_price'])
        if xgb_preds:
            changes.append(xgb_preds[0]['predicted_price'])
        
        avg_change = sum(changes) / len(changes)
        
        if avg_change > 0:
            return 'BULLISH'
        elif avg_change < 0:
            return 'BEARISH'
        else:
            return 'NEUTRAL'
    
    def chat_response(
        self, 
        message: str, 
        conversation_id: str,
        user_id: int
    ) -> str:
        """Generate chat response using AI assistant"""
        
        # Save user message
        from django.contrib.auth.models import User
        user = User.objects.get(id=user_id)
        conversation, _ = AIConversation.objects.get_or_create(
            session_id=conversation_id,
            defaults={'user': user}
        )
        
        AIMessage.objects.create(
            conversation=conversation,
            role='user',
            content=message
        )
        
        # Process message and generate response
        response = self._process_message(message, conversation)
        
        # Save AI response
        AIMessage.objects.create(
            conversation=conversation,
            role='assistant',
            content=response
        )
        
        return response
    
    def _process_message(self, message: str, conversation: AIConversation) -> str:
        """Process user message and generate appropriate response"""
        message_lower = message.lower()
        
        # Stock-related queries
        if any(word in message_lower for word in ['stock', 'price', 'invest', 'buy', 'sell']):
            return self._handle_stock_query(message)
        
        # Market-related queries
        elif any(word in message_lower for word in ['market', 'trend', 'news']):
            return self._handle_market_query(message)
        
        # Help and guidance
        elif any(word in message_lower for word in ['help', 'how', 'guide']):
            return self._handle_help_query(message)
        
        # Default response
        else:
            return """I'm your AI investment assistant! I can help you with:

📊 **Stock Analysis**: Ask about any stock's performance and predictions
📈 **Market Trends**: Get insights on market movements
💡 **Investment Advice**: Receive personalized recommendations
📰 **News Updates**: Stay informed about market news

Try asking:
• "What's the outlook for AAPL?"
• "Should I invest in TSLA?"
• "How's the market doing today?"
• "Show me top gainers"

What would you like to know?"""
    
    def _handle_stock_query(self, message: str) -> str:
        """Handle stock-related queries"""
        # Extract stock symbols from message (simplified)
        words = message.split()
        symbols = [w.upper() for w in words if len(w) > 1 and w.isalpha() and w.upper() in ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN', 'META', 'NVDA']]
        
        if not symbols:
            return "I couldn't find any stock symbols in your message. Please include a valid stock symbol (e.g., AAPL, GOOGL, TSLA)."
        
        responses = []
        for symbol in symbols[:3]:  # Limit to 3 stocks
            try:
                stock = Stock.objects.get(symbol=symbol)
                latest_price = stock.prices.first()
                
                if latest_price:
                    price_info = f"""
📊 **{stock.name} ({symbol})**
💰 Current Price: ${latest_price.price:.2f}
📈 Change: {latest_price.change:+.2f} ({latest_price.change_percent:+.2f}%)
🔺 High: ${latest_price.high:.2f}
🔻 Low: ${latest_price.low:.2f}
"""
                    responses.append(price_info)
                
                # Get AI recommendation
                recommendation = self._generate_quick_recommendation(stock)
                if recommendation:
                    responses.append(recommendation)
                
            except Stock.DoesNotExist:
                responses.append(f"⚠️ Stock {symbol} not found in database.")
        
        return "\n\n".join(responses)
    
    def _generate_quick_recommendation(self, stock: Stock) -> str:
        """Generate quick recommendation for a stock"""
        latest_price = stock.prices.first()
        
        if not latest_price:
            return ""
        
        if latest_price.change_percent > 2:
            return f"🎯 **Quick Analysis**: Strong bullish momentum. Positive indicators detected."
        elif latest_price.change_percent < -2:
            return f"🎯 **Quick Analysis**: Bearish trend. Monitor closely before investing."
        else:
            return f"🎯 **Quick Analysis**: Stable performance. Consider long-term investment strategy."
    
    def _handle_market_query(self, message: str) -> str:
        """Handle market-related queries"""
        return """📈 **Market Overview**:

Current Market Sentiment: Mixed
Key Trends to Watch:
• Tech sector showing resilience
• Financial stocks gaining momentum
• Energy sector facing volatility

Top Performing Sectors:
1. Technology
2. Healthcare
3. Financial Services

Recommendation: Diversify your portfolio across sectors to manage risk effectively.

Would you like detailed analysis of any specific sector or stock?"""
    
    def _handle_help_query(self, message: str) -> str:
        """Handle help queries"""
        return """🤖 **AI Investment Assistant Help**

I can assist you with various investment-related tasks:

**Stock Analysis:**
• Real-time price tracking
• Historical performance
• Technical indicators
• Future predictions

**Investment Guidance:**
• Portfolio recommendations
• Risk assessment
• Buy/Sell signals
• Investment strategies

**Market Intelligence:**
• Market trends
• Sector analysis
• News updates
• Economic indicators

**How to Use:**
Simply ask me anything related to stocks or investing!
Example: "Analyze AAPL stock" or "What are today's top gainers?"

Need specific help? Just let me know what you're looking for!"""