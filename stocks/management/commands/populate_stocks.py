from django.core.management.base import BaseCommand
from stocks.models import Stock, StockPrice
from stocks.services import FinnhubAPI, StockDataService
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Populate the database with initial stock data'

    def handle(self, *args, **options):
        self.stdout.write('Populating stock data...')
        
        # Popular US stocks
        popular_stocks = [
            'AAPL', 'MSFT', 'GOOGL', 'GOOG', 'AMZN', 'TSLA', 'META', 'NVDA',
            'NFLX', 'AMD', 'INTC', 'BA', 'DIS', 'V', 'MA', 'JPM', 'BAC',
            'WMT', 'PG', 'JNJ', 'UNH', 'HD', 'KO', 'PEP', 'MRK', 'ABBV',
            'CVX', 'XOM', 'COP', 'NEE', 'SO', 'DUK', 'D', 'EXC', 'AEP',
            'LIN', 'LMT', 'RTX', 'GD', 'NOC', 'CAT', 'DE', 'CMI', 'MMM'
        ]
        
        finnhub = FinnhubAPI()
        stock_service = StockDataService()
        
        created_count = 0
        updated_count = 0
        
        for symbol in popular_stocks:
            try:
                self.stdout.write(f'Processing {symbol}...')
                
                # Get company profile
                profile = finnhub.get_company_profile(symbol)
                if not profile:
                    self.stdout.write(self.style.WARNING(f'No profile found for {symbol}'))
                    continue
                
                # Create or update stock
                stock, created = Stock.objects.update_or_create(
                    symbol=profile['ticker'],
                    defaults={
                        'name': profile['name'],
                        'exchange': profile['exchange'],
                        'logo_url': profile.get('logo', ''),
                        'website': profile.get('website', ''),
                        'industry': profile.get('industry', ''),
                        'market_cap': profile.get('market_cap', 0),
                        'description': profile.get('description', ''),
                        'is_active': True
                    }
                )
                
                if created:
                    created_count += 1
                    self.stdout.write(self.style.SUCCESS(f'Created stock: {symbol}'))
                else:
                    updated_count += 1
                    self.stdout.write(self.style.SUCCESS(f'Updated stock: {symbol}'))
                
                # Get current price
                quote = finnhub.get_stock_quote(symbol)
                if quote and quote.get('current_price'):
                    StockPrice.objects.create(
                        stock=stock,
                        price=quote['current_price'],
                        change=quote['change'],
                        change_percent=quote['change_percent'],
                        high=quote['high'],
                        low=quote['low'],
                        open_price=quote['open'],
                        close_price=quote['current_price'],
                        volume=0,
                        timestamp=quote['timestamp']
                    )
                    
                    # Update historical data
                    hist_count = stock_service.update_historical_data(symbol)
                    if hist_count > 0:
                        self.stdout.write(f'  Updated {hist_count} historical records')
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error processing {symbol}: {str(e)}'))
                logger.error(f'Error processing {symbol}: {str(e)}')
                continue
        
        self.stdout.write('\nSummary:')
        self.stdout.write(f'Created: {created_count} stocks')
        self.stdout.write(f'Updated: {updated_count} stocks')
        self.stdout.write(self.style.SUCCESS('Stock data population complete!'))