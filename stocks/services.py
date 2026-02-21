import requests
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from django.conf import settings
from stocks.models import Stock, StockPrice, HistoricalData
import pandas as pd

logger = logging.getLogger(__name__)


class FinnhubAPI:
    """Service for interacting with Finnhub API"""
    
    def __init__(self):
        self.api_key = settings.FINNHUB_API_KEY
        self.base_url = "https://finnhub.io/api/v1"
    
    def _make_request(self, endpoint: str, params: Dict = None) -> Dict:
        """Make API request with error handling"""
        try:
            if params is None:
                params = {}
            params['token'] = self.api_key
            
            response = requests.get(
                f"{self.base_url}{endpoint}",
                params=params,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            return {}
    
    def get_stock_quote(self, symbol: str) -> Optional[Dict]:
        """Get real-time stock quote"""
        data = self._make_request('/quote', {'symbol': symbol})
        if data and 'c' in data:
            return {
                'current_price': data['c'],
                'change': data['d'],
                'change_percent': data['dp'],
                'high': data['h'],
                'low': data['l'],
                'open': data['o'],
                'previous_close': data['pc'],
                'timestamp': datetime.now()
            }
        return None
    
    def get_company_profile(self, symbol: str) -> Optional[Dict]:
        """Get company profile information"""
        data = self._make_request('/stock/profile2', {'symbol': symbol})
        if data:
            return {
                'name': data.get('name', ''),
                'ticker': data.get('ticker', ''),
                'exchange': data.get('exchange', ''),
                'logo': data.get('logo', ''),
                'website': data.get('weburl', ''),
                'industry': data.get('finnhubIndustry', ''),
                'market_cap': data.get('marketCapitalization', 0),
                'description': data.get('description', '')
            }
        return None
    
    def get_historical_data(self, symbol: str, days: int = 365) -> List[Dict]:
        """Get historical stock data"""
        to_date = datetime.now()
        from_date = to_date - timedelta(days=days)
        
        data = self._make_request('/stock/candle', {
            'symbol': symbol,
            'resolution': 'D',
            'from': int(from_date.timestamp()),
            'to': int(to_date.timestamp())
        })
        
        if data and data.get('s') == 'ok':
            historical_data = []
            for i, timestamp in enumerate(data['t']):
                historical_data.append({
                    'date': datetime.fromtimestamp(timestamp),
                    'open': data['o'][i],
                    'high': data['h'][i],
                    'low': data['l'][i],
                    'close': data['c'][i],
                    'volume': data['v'][i]
                })
            return historical_data
        return []
    
    def get_market_news(self, symbol: str = None, category: str = 'general') -> List[Dict]:
        """Get market news"""
        params = {'category': category}
        if symbol:
            params['symbol'] = symbol
        
        data = self._make_request('/news', params)
        if isinstance(data, list):
            return [
                {
                    'title': item.get('headline', ''),
                    'summary': item.get('summary', ''),
                    'source': item.get('source', ''),
                    'url': item.get('url', ''),
                    'datetime': datetime.fromtimestamp(item['datetime']) if 'datetime' in item else None,
                    'image': item.get('image', ''),
                    'related': item.get('related', '')
                }
                for item in data[:10]
            ]
        return []
    
    def search_symbols(self, query: str) -> List[Dict]:
        """Search for stock symbols"""
        data = self._make_request('/search', {'q': query})
        if data and 'result' in data:
            return [
                {
                    'symbol': item.get('symbol', ''),
                    'name': item.get('description', ''),
                    'type': item.get('type', '')
                }
                for item in data['result'][:20]
            ]
        return []
    
    def get_peer_companies(self, symbol: str) -> List[str]:
        """Get peer companies"""
        data = self._make_request('/stock/peers', {'symbol': symbol})
        if isinstance(data, list):
            return data
        return []


class StockDataService:
    """Service for managing stock data"""
    
    def __init__(self):
        self.finnhub = FinnhubAPI()
    
    def update_stock_prices(self, symbols: List[str]) -> int:
        """Update prices for multiple stocks"""
        updated = 0
        for symbol in symbols:
            try:
                quote = self.finnhub.get_stock_quote(symbol)
                if quote:
                    stock, created = Stock.objects.get_or_create(
                        symbol=symbol.upper(),
                        defaults={'name': symbol, 'exchange': 'NASDAQ'}
                    )
                    
                    StockPrice.objects.create(
                        stock=stock,
                        price=quote['current_price'],
                        change=quote['change'],
                        change_percent=quote['change_percent'],
                        high=quote['high'],
                        low=quote['low'],
                        open_price=quote['open'],
                        close_price=quote['current_price'],
                        volume=0,  # Volume not available in quote endpoint
                        timestamp=quote['timestamp']
                    )
                    updated += 1
                    logger.info(f"Updated price for {symbol}")
            except Exception as e:
                logger.error(f"Failed to update {symbol}: {e}")
        
        return updated
    
    def update_historical_data(self, symbol: str) -> int:
        """Update historical data for a stock"""
        try:
            stock = Stock.objects.get(symbol=symbol.upper())
            historical = self.finnhub.get_historical_data(symbol, days=365)
            
            created_count = 0
            for data in historical:
                _, created = HistoricalData.objects.get_or_create(
                    stock=stock,
                    date=data['date'].date(),
                    defaults={
                        'open_price': data['open'],
                        'high_price': data['high'],
                        'low_price': data['low'],
                        'close_price': data['close'],
                        'volume': data['volume'],
                        'adjusted_close': data['close']
                    }
                )
                if created:
                    created_count += 1
            
            logger.info(f"Updated {created_count} historical records for {symbol}")
            return created_count
        except Stock.DoesNotExist:
            logger.error(f"Stock {symbol} not found")
            return 0
        except Exception as e:
            logger.error(f"Failed to update historical data for {symbol}: {e}")
            return 0
    
    def get_stock_dataframe(self, symbol: str, days: int = 365) -> Optional[pd.DataFrame]:
        """Get historical data as pandas DataFrame"""
        try:
            stock = Stock.objects.get(symbol=symbol.upper())
            historical = HistoricalData.objects.filter(
                stock=stock,
                date__gte=datetime.now().date() - timedelta(days=days)
            ).order_by('date')
            
            data = {
                'date': [h.date for h in historical],
                'open': [float(h.open_price) for h in historical],
                'high': [float(h.high_price) for h in historical],
                'low': [float(h.low_price) for h in historical],
                'close': [float(h.close_price) for h in historical],
                'volume': [h.volume for h in historical]
            }
            
            return pd.DataFrame(data).set_index('date')
        except Stock.DoesNotExist:
            return None


class RealTimeDataFetcher:
    """Service for fetching real-time data updates"""
    
    def __init__(self):
        self.finnhub = FinnhubAPI()
    
    def get_market_summary(self) -> Dict:
        """Get overall market summary"""
        popular_stocks = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX']
        summary = []
        
        for symbol in popular_stocks:
            quote = self.finnhub.get_stock_quote(symbol)
            if quote:
                summary.append({
                    'symbol': symbol,
                    'price': quote['current_price'],
                    'change': quote['change'],
                    'change_percent': quote['change_percent'],
                    'high': quote['high'],
                    'low': quote['low']
                })
        
        return {
            'stocks': summary,
            'timestamp': datetime.now()
        }
    
    def get_top_gainers_losers(self) -> Dict:
        """Get top gainers and losers"""
        # This would typically use a different endpoint or screener
        # For now, we'll return a placeholder
        return {
            'gainers': [],
            'losers': [],
            'timestamp': datetime.now()
        }