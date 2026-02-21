import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async
from .services import RealTimeDataFetcher

logger = logging.getLogger(__name__)


class StockConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for real-time stock updates"""
    
    async def connect(self):
        """Handle WebSocket connection"""
        await self.accept()
        self.data_fetcher = RealTimeDataFetcher()
        
        # Start sending updates
        await self.send_stock_updates()
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection"""
        pass
    
    async def receive(self, text_data):
        """Handle incoming WebSocket messages"""
        try:
            data = json.loads(text_data)
            action = data.get('action')
            
            if action == 'subscribe':
                symbols = data.get('symbols', [])
                await self.send_subscribed_updates(symbols)
            elif action == 'get_market_summary':
                await self.send_market_summary()
                
        except Exception as e:
            logger.error(f"Error receiving message: {e}")
            await self.send_error(str(e))
    
    async def send_stock_updates(self):
        """Send periodic stock updates"""
        try:
            summary = await sync_to_async(self.data_fetcher.get_market_summary)()
            await self.send(json.dumps({
                'type': 'market_update',
                'data': summary
            }))
        except Exception as e:
            logger.error(f"Error sending updates: {e}")
    
    async def send_market_summary(self):
        """Send market summary"""
        try:
            summary = await sync_to_async(self.data_fetcher.get_market_summary)()
            await self.send(json.dumps({
                'type': 'market_summary',
                'data': summary
            }))
        except Exception as e:
            logger.error(f"Error sending market summary: {e}")
    
    async def send_subscribed_updates(self, symbols):
        """Send updates for subscribed symbols"""
        try:
            from stocks.models import Stock, StockPrice
            from django.db.models import Q
            
            updates = await sync_to_async(
                lambda: list(
                    StockPrice.objects.filter(
                        stock__symbol__in=symbols
                    ).select_related('stock').order_by('-timestamp')[:10]
                )
            )()
            
            data = [{
                'symbol': item.stock.symbol,
                'price': float(item.price),
                'change': float(item.change),
                'change_percent': float(item.change_percent),
                'timestamp': item.timestamp.isoformat(),
            } for item in updates]
            
            await self.send(json.dumps({
                'type': 'stock_updates',
                'data': data
            }))
            
        except Exception as e:
            logger.error(f"Error sending subscribed updates: {e}")
    
    async def send_error(self, message):
        """Send error message"""
        await self.send(json.dumps({
            'type': 'error',
            'message': message
        }))