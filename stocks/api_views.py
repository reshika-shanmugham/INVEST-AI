from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.db.models import Q
from .models import Stock, StockPrice, HistoricalData, Watchlist, Portfolio
from .services import FinnhubAPI, StockDataService, RealTimeDataFetcher
from predictions.ml_models import StockLSTMModel, XGBoostPredictor, IsolationForestAnomalyDetector
import logging

logger = logging.getLogger(__name__)


class StockViewSet(viewsets.ViewSet):
    """API endpoint for stock operations"""
    permission_classes = [AllowAny]
    
    def list(self, request):
        """List all stocks"""
        search = request.query_params.get('search', '')
        stocks = Stock.objects.filter(is_active=True)
        
        if search:
            stocks = stocks.filter(
                Q(symbol__icontains=search) |
                Q(name__icontains=search)
            )
        
        data = [{
            'symbol': stock.symbol,
            'name': stock.name,
            'exchange': stock.exchange,
            'sector': stock.sector,
            'latest_price': float(stock.prices.first().price) if stock.prices.exists() else None,
            'change': float(stock.prices.first().change) if stock.prices.exists() else None,
            'change_percent': float(stock.prices.first().change_percent) if stock.prices.exists() else None,
        } for stock in stocks[:50]]
        
        return Response(data)
    
    def retrieve(self, request, pk=None):
        """Get stock details"""
        try:
            stock = Stock.objects.get(symbol=pk.upper())
            latest_price = stock.prices.first()
            
            data = {
                'symbol': stock.symbol,
                'name': stock.name,
                'description': stock.description,
                'exchange': stock.exchange,
                'sector': stock.sector,
                'industry': stock.industry,
                'market_cap': stock.market_cap,
                'logo_url': stock.logo_url,
                'website': stock.website,
                'price': {
                    'current': float(latest_price.price) if latest_price else None,
                    'change': float(latest_price.change) if latest_price else None,
                    'change_percent': float(latest_price.change_percent) if latest_price else None,
                    'high': float(latest_price.high) if latest_price else None,
                    'low': float(latest_price.low) if latest_price else None,
                    'open': float(latest_price.open_price) if latest_price else None,
                    'volume': latest_price.volume if latest_price else None,
                }
            }
            
            return Response(data)
        except Stock.DoesNotExist:
            return Response(
                {'error': 'Stock not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['get'])
    def historical(self, request, pk=None):
        """Get historical data for stock"""
        try:
            stock = Stock.objects.get(symbol=pk.upper())
            days = int(request.query_params.get('days', 365))
            
            historical_data = HistoricalData.objects.filter(
                stock=stock
            ).order_by('date')[:days]
            
            data = [{
                'date': h.date.strftime('%Y-%m-%d'),
                'open': float(h.open_price),
                'high': float(h.high_price),
                'low': float(h.low_price),
                'close': float(h.close_price),
                'volume': h.volume,
            } for h in historical_data]
            
            return Response(data)
        except Stock.DoesNotExist:
            return Response(
                {'error': 'Stock not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['get'])
    def predictions(self, request, pk=None):
        """Get ML predictions for stock"""
        try:
            symbol = pk.upper()
            days_ahead = int(request.query_params.get('days', 7))
            
            # Get predictions from LSTM and XGBoost
            lstm_model = StockLSTMModel()
            xgboost_model = XGBoostPredictor()
            
            lstm_predictions = lstm_model.predict(symbol, days_ahead=days_ahead)
            xgb_predictions = xgboost_model.predict(symbol, days_ahead=days_ahead)
            
            # Get anomaly detection
            anomaly_detector = IsolationForestAnomalyDetector()
            anomalies = anomaly_detector.detect_anomalies(symbol, days=30)
            
            data = {
                'symbol': symbol,
                'lstm_predictions': lstm_predictions,
                'xgboost_predictions': xgb_predictions,
                'anomalies': anomalies,
                'consensus': self._calculate_consensus(lstm_predictions, xgb_predictions)
            }
            
            return Response(data)
        except Exception as e:
            logger.error(f"Error getting predictions: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def _calculate_consensus(self, lstm_preds, xgb_preds):
        """Calculate consensus between models"""
        if not lstm_preds and not xgb_preds:
            return {'trend': 'NEUTRAL', 'confidence': 0}
        
        lstm_change = 0
        xgb_change = 0
        
        if lstm_preds:
            lstm_change = (lstm_preds[-1]['predicted_price'] - lstm_preds[0]['predicted_price']) / lstm_preds[0]['predicted_price'] * 100
        
        if xgb_preds:
            xgb_change = (xgb_preds[-1]['predicted_price'] - xgb_preds[0]['predicted_price']) / xgb_preds[0]['predicted_price'] * 100
        
        avg_change = (lstm_change + xgb_change) / 2
        
        trend = 'BULLISH' if avg_change > 2 else 'BEARISH' if avg_change < -2 else 'NEUTRAL'
        confidence = min(90, max(60, 70 + abs(avg_change)))
        
        return {
            'trend': trend,
            'confidence': confidence,
            'lstm_change': lstm_change,
            'xgb_change': xgb_change,
            'average_change': avg_change
        }


class WatchlistViewSet(viewsets.ViewSet):
    """API endpoint for watchlist operations"""
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        """Get user's watchlist"""
        watchlist = Watchlist.objects.filter(user=request.user).select_related('stock')
        
        data = [{
            'symbol': item.stock.symbol,
            'name': item.stock.name,
            'added_at': item.added_at.isoformat(),
            'notes': item.notes,
            'current_price': float(item.stock.prices.first().price) if item.stock.prices.exists() else None,
            'change_percent': float(item.stock.prices.first().change_percent) if item.stock.prices.exists() else None,
        } for item in watchlist]
        
        return Response(data)
    
    def create(self, request):
        """Add stock to watchlist"""
        symbol = request.data.get('symbol')
        
        try:
            stock = Stock.objects.get(symbol=symbol.upper())
            watchlist, created = Watchlist.objects.get_or_create(
                user=request.user,
                stock=stock,
                defaults={'notes': request.data.get('notes', '')}
            )
            
            if created:
                return Response({'success': True, 'message': 'Added to watchlist'})
            else:
                return Response(
                    {'success': False, 'message': 'Already in watchlist'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except Stock.DoesNotExist:
            return Response(
                {'success': False, 'error': 'Stock not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    def destroy(self, request, pk=None):
        """Remove stock from watchlist"""
        try:
            watchlist = Watchlist.objects.get(
                user=request.user,
                stock__symbol=pk.upper()
            )
            watchlist.delete()
            return Response({'success': True})
        except Watchlist.DoesNotExist:
            return Response(
                {'error': 'Stock not in watchlist'},
                status=status.HTTP_404_NOT_FOUND
            )


class PortfolioViewSet(viewsets.ViewSet):
    """API endpoint for portfolio operations"""
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        """Get user's portfolio"""
        portfolio = Portfolio.objects.filter(user=request.user).select_related('stock')
        
        data = [{
            'symbol': item.stock.symbol,
            'name': item.stock.name,
            'quantity': item.quantity,
            'average_buy_price': float(item.average_buy_price),
            'total_investment': float(item.total_investment),
            'current_value': float(item.current_value) if item.current_value else None,
            'profit_loss': float(item.profit_loss) if item.profit_loss else None,
            'profit_loss_percent': float(item.profit_loss_percent) if item.profit_loss_percent else None,
        } for item in portfolio]
        
        return Response(data)
    
    def create(self, request):
        """Add to portfolio"""
        symbol = request.data.get('symbol')
        quantity = int(request.data.get('quantity', 1))
        price = float(request.data.get('price', 0))
        
        try:
            stock = Stock.objects.get(symbol=symbol.upper())
            total_investment = quantity * price
            
            # Check if already in portfolio
            existing = Portfolio.objects.filter(
                user=request.user,
                stock=stock
            ).first()
            
            if existing:
                # Update existing holding
                total_quantity = existing.quantity + quantity
                total_cost = (existing.quantity * existing.average_buy_price) + total_investment
                existing.quantity = total_quantity
                existing.average_buy_price = total_cost / total_quantity
                existing.total_investment += total_investment
                existing.save()
            else:
                # Create new holding
                Portfolio.objects.create(
                    user=request.user,
                    stock=stock,
                    quantity=quantity,
                    average_buy_price=price,
                    total_investment=total_investment
                )
            
            return Response({'success': True, 'message': 'Added to portfolio'})
        except Stock.DoesNotExist:
            return Response(
                {'success': False, 'error': 'Stock not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class MarketDataViewSet(viewsets.ViewSet):
    """API endpoint for market data"""
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get market summary"""
        data_fetcher = RealTimeDataFetcher()
        summary = data_fetcher.get_market_summary()
        return Response(summary)
    
    @action(detail=False, methods=['get'])
    def gainers(self, request):
        """Get top gainers"""
        gainers = StockPrice.objects.filter(
            change_percent__gt=0
        ).select_related('stock').order_by('-change_percent')[:20]
        
        data = [{
            'symbol': item.stock.symbol,
            'name': item.stock.name,
            'price': float(item.price),
            'change': float(item.change),
            'change_percent': float(item.change_percent),
            'volume': item.volume,
        } for item in gainers]
        
        return Response(data)
    
    @action(detail=False, methods=['get'])
    def losers(self, request):
        """Get top losers"""
        losers = StockPrice.objects.filter(
            change_percent__lt=0
        ).select_related('stock').order_by('change_percent')[:20]
        
        data = [{
            'symbol': item.stock.symbol,
            'name': item.stock.name,
            'price': float(item.price),
            'change': float(item.change),
            'change_percent': float(item.change_percent),
            'volume': item.volume,
        } for item in losers]
        
        return Response(data)