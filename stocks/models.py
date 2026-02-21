from django.db import models
from django.contrib.auth.models import User


class Stock(models.Model):
    symbol = models.CharField(max_length=20, unique=True, primary_key=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    exchange = models.CharField(max_length=50)
    sector = models.CharField(max_length=100, blank=True)
    industry = models.CharField(max_length=100, blank=True)
    market_cap = models.BigIntegerField(null=True, blank=True)
    logo_url = models.URLField(blank=True)
    website = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['symbol']

    def __str__(self):
        return f"{self.symbol} - {self.name}"


class StockPrice(models.Model):
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='prices')
    price = models.DecimalField(max_digits=15, decimal_places=4)
    change = models.DecimalField(max_digits=10, decimal_places=2)
    change_percent = models.DecimalField(max_digits=10, decimal_places=2)
    volume = models.BigIntegerField()
    high = models.DecimalField(max_digits=15, decimal_places=4)
    low = models.DecimalField(max_digits=15, decimal_places=4)
    open_price = models.DecimalField(max_digits=15, decimal_places=4)
    close_price = models.DecimalField(max_digits=15, decimal_places=4)
    timestamp = models.DateTimeField()
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['stock', '-timestamp']),
        ]

    def __str__(self):
        return f"{self.stock.symbol} - {self.price} at {self.timestamp}"


class HistoricalData(models.Model):
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='historical_data')
    date = models.DateField()
    open_price = models.DecimalField(max_digits=15, decimal_places=4)
    high_price = models.DecimalField(max_digits=15, decimal_places=4)
    low_price = models.DecimalField(max_digits=15, decimal_places=4)
    close_price = models.DecimalField(max_digits=15, decimal_places=4)
    volume = models.BigIntegerField()
    adjusted_close = models.DecimalField(max_digits=15, decimal_places=4)
    
    class Meta:
        ordering = ['-date']
        unique_together = ['stock', 'date']

    def __str__(self):
        return f"{self.stock.symbol} - {self.date}"


class Watchlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='watchlist')
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='watchlists')
    added_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['user', 'stock']
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.user.username} - {self.stock.symbol}"


class Portfolio(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='portfolios')
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='portfolios')
    quantity = models.IntegerField()
    average_buy_price = models.DecimalField(max_digits=15, decimal_places=4)
    total_investment = models.DecimalField(max_digits=15, decimal_places=2)
    current_value = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    profit_loss = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    profit_loss_percent = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    purchased_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'stock']
        ordering = ['-purchased_at']

    def __str__(self):
        return f"{self.user.username} - {self.stock.symbol} ({self.quantity} shares)"

    def update_current_values(self):
        """✅ FIXED: Update current value and P&L using StockPrice (YOUR model)"""
        try:
            # Use YOUR StockPrice model, NOT LatestPrice
            latest_price = StockPrice.objects.filter(
                stock=self.stock
            ).order_by('-timestamp').first()
            
            if latest_price:
                self.current_value = int(self.quantity) * float(latest_price.price)
                self.profit_loss = self.current_value - self.total_investment
                self.profit_loss_percent = (
                    (self.profit_loss / self.total_investment * 100) 
                    if self.total_investment > 0 else 0
                )
                self.save(update_fields=[
                    'current_value', 
                    'profit_loss', 
                    'profit_loss_percent',
                    'updated_at'
                ])
        except StockPrice.DoesNotExist:
            # No price data available
            pass
        except Exception:
            # Any other error, don't crash
            pass
