from django.core.management.base import BaseCommand
from stocks.models import Stock
from stocks.services import StockDataService
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Update stock prices for all active stocks'

    def handle(self, *args, **options):
        self.stdout.write('Updating stock prices...')
        
        stock_service = StockDataService()
        
        # Get all active stocks
        active_stocks = Stock.objects.filter(is_active=True).values_list('symbol', flat=True)
        
        if not active_stocks:
            self.stdout.write(self.style.WARNING('No active stocks found'))
            return
        
        # Update prices
        updated = stock_service.update_stock_prices(list(active_stocks))
        
        self.stdout.write(self.style.SUCCESS(f'Updated prices for {updated} stocks'))