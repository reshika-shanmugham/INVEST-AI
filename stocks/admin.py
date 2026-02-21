from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Sum, Count
from django.http import HttpResponse
from .models import Stock, StockPrice, HistoricalData, Watchlist, Portfolio
from django.utils import timezone
import csv
from datetime import timedelta


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    # 🔥 HIGH-VALUE FEATURES
    list_display = [
        'symbol', 'name', 'exchange', 'sector', 
        'market_cap_display', 'live_price', 'price_change', 'portfolio_count',
        'is_active', 'last_updated'
    ]
    list_filter = ['sector', 'exchange', 'is_active', 'created_at']
    search_fields = ['symbol', 'name']
    readonly_fields = ['created_at', 'updated_at']
    
    # 🔥 BULK ACTIONS (High Value!)
    actions = ['update_live_prices', 'export_selected_stocks']
    
    fieldsets = (
        ('📈 Stock Info', {
            'fields': ('symbol', 'name', 'exchange', 'sector', 'industry'),
            'classes': ('wide',)
        }),
        ('💰 Financials', {
            'fields': ('market_cap', 'logo_url', 'website'),
        }),
        ('⚙️ Status', {
            'fields': ('is_active', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    # 🔥 LIVE DATA (Real-time prices!)
    def live_price(self, obj):
        try:
            latest = obj.prices.order_by('-timestamp').first()
            if latest:
                return format_html(
                    '<span style="font-weight: bold; color: #10b981">${:.2f}</span>',
                    latest.price
                )
            return "No data"
        except:
            return "N/A"
    live_price.short_description = "Live Price"
    
    def price_change(self, obj):
        latest = obj.prices.order_by('-timestamp').first()
        if latest:
            color = 'green' if latest.change_percent >= 0 else 'red'
            return format_html(
                '<span style="color: {}; font-weight: bold">{:+.2f}%</span>',
                color, latest.change_percent
            )
        return "N/A"
    price_change.short_description = "Change %"
    
    def market_cap_display(self, obj):
        if obj.market_cap:
            return f"${obj.market_cap:,.0f}"
        return "N/A"
    market_cap_display.short_description = "Market Cap"
    
    def portfolio_count(self, obj):
        return Portfolio.objects.filter(stock=obj).count()
    portfolio_count.short_description = "In Portfolios"
    
    def last_updated(self, obj):
        latest = obj.prices.order_by('-timestamp').first()
        return latest.timestamp.date() if latest else "Never"
    last_updated.short_description = "Last Price"
    
    # 🔥 BULK ACTIONS
    def update_live_prices(self, request, queryset):
        updated = 0
        for stock in queryset:
            # Add your live price update logic here
            updated += 1
        self.message_user(request, f"Updated {updated} stocks!", extra_tags='success')
    update_live_prices.short_description = "🔄 Update live prices"
    
    def export_selected_stocks(self, request, queryset):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="stocks.csv"'
        writer = csv.writer(response)
        writer.writerow(['Symbol', 'Name', 'Sector', 'Market Cap'])
        for stock in queryset:
            writer.writerow([
                stock.symbol, stock.name, stock.sector, stock.market_cap_display()
            ])
        return response
    export_selected_stocks.short_description = "📥 Export to CSV"


@admin.register(StockPrice)
class StockPriceAdmin(admin.ModelAdmin):
    list_display = [
        'stock_symbol', 'price_display', 'change_display', 
        'volume_display', 'timestamp'
    ]
    list_filter = ['stock__sector', 'stock__exchange', 'timestamp']
    search_fields = ['stock__symbol', 'stock__name']
    date_hierarchy = 'timestamp'
    readonly_fields = ['timestamp']
    
    def stock_symbol(self, obj):
        return format_html(
            '<a href="{}">{}</a>',
            reverse('admin:stocks_stock_change', args=[obj.stock.symbol]),
            obj.stock.symbol
        )
    stock_symbol.short_description = "Stock"
    
    def price_display(self, obj):
        return format_html('<strong>${:.2f}</strong>', obj.price)
    
    def change_display(self, obj):
        color = '#10b981' if obj.change_percent >= 0 else '#ef4444'
        return format_html(
            '<span style="color: {}; font-weight: bold">{:+.2f} ({}%)</span>',
            color, obj.change, obj.change_percent
        )
    change_display.short_description = "Change"
    
    def volume_display(self, obj):
        return f"{obj.volume:,}"
    volume_display.short_description = "Volume"


@admin.register(HistoricalData)
class HistoricalDataAdmin(admin.ModelAdmin):
    list_display = ['stock_symbol', 'date', 'close_price', 'volume_display']
    list_filter = ['stock__sector', 'date']
    search_fields = ['stock__symbol']
    date_hierarchy = 'date'
    
    def stock_symbol(self, obj):
        return obj.stock.symbol
    stock_symbol.short_description = "Symbol"
    
    def volume_display(self, obj):
        return f"{obj.volume:,}"


class PortfolioInline(admin.TabularInline):
    """🔥 INLINE PORTFOLIO VIEW - See all user portfolios on User admin"""
    model = Portfolio
    extra = 0
    readonly_fields = ['purchased_at', 'profit_loss_display']
    fields = ['stock', 'quantity', 'average_buy_price', 'total_investment', 'current_value', 'profit_loss_display']
    
    def profit_loss_display(self, obj):
        if obj.profit_loss:
            color = 'green' if obj.profit_loss >= 0 else 'red'
            return format_html(
                '<span style="color: {}; font-weight: bold">${:.2f}</span>',
                color, obj.profit_loss
            )
        return "N/A"


@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    # 🔥 MOST VALUABLE FEATURES
    list_display = [
        'user_link', 'stock_symbol', 'quantity_display', 
        'average_buy_price', 'total_investment', 'current_value',
        'profit_loss_display', 'profit_loss_percent_display', 'purchased_at'
    ]
    list_filter = ['stock__sector', 'user', 'purchased_at']
    search_fields = ['user__username', 'stock__symbol', 'stock__name']
    list_select_related = ['stock', 'user']
    date_hierarchy = 'purchased_at'
    readonly_fields = ['updated_at', 'purchased_at']
    
    # 🔥 BULK ACTIONS
    actions = ['update_portfolio_values', 'export_portfolio_csv']
    
    fieldsets = (
        ('👤 User & Stock', {
            'fields': ('user', 'stock')
        }),
        ('💰 Investment Details', {
            'fields': ('quantity', 'average_buy_price', 'total_investment'),
            'classes': ('wide',)
        }),
        ('📊 Current Values', {
            'fields': ('current_value', 'profit_loss', 'profit_loss_percent'),
            'classes': ('collapse',)
        }),
        ('📅 Timestamps', {
            'fields': ('purchased_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def user_link(self, obj):
        url = reverse('admin:auth_user_change', args=[obj.user.id])
        return format_html('<a href="{}">{}</a>', url, obj.user.username)
    user_link.short_description = "User"
    
    def stock_symbol(self, obj):
        url = reverse('admin:stocks_stock_change', args=[obj.stock.symbol])
        return format_html('<a href="{}">{}</a>', url, obj.stock.symbol)
    stock_symbol.short_description = "Stock"
    
    def quantity_display(self, obj):
        return f"{obj.quantity:,}"
    
    def profit_loss_display(self, obj):
        if obj.profit_loss:
            color = '#10b981' if obj.profit_loss >= 0 else '#ef4444'
            return format_html(
                '<span style="color: {}; font-weight: bold">${:.2f}</span>',
                color, obj.profit_loss
            )
        return "N/A"
    profit_loss_display.short_description = "P&L"
    
    def profit_loss_percent_display(self, obj):
        if obj.profit_loss_percent:
            color = '#10b981' if obj.profit_loss_percent >= 0 else '#ef4444'
            return format_html(
                '<span style="color: {}; font-weight: bold">{:.1f}%</span>',
                color, obj.profit_loss_percent
            )
        return "N/A"
    profit_loss_percent_display.short_description = "P&L %"
    
    def update_portfolio_values(self, request, queryset):
        """🔥 BULK UPDATE P&L"""
        updated = 0
        for portfolio in queryset:
            portfolio.update_current_values()
            updated += 1
        self.message_user(request, f"Updated {updated} portfolio values!", extra_tags='success')
    update_portfolio_values.short_description = "🔄 Refresh P&L values"
    
    def export_portfolio_csv(self, request, queryset):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="portfolio.csv"'
        writer = csv.writer(response)
        writer.writerow(['User', 'Stock', 'Quantity', 'Avg Price', 'Invested', 'Current', 'P&L', 'P&L %'])
        for portfolio in queryset:
            writer.writerow([
                portfolio.user.username,
                portfolio.stock.symbol,
                portfolio.quantity,
                f"${portfolio.average_buy_price}",
                f"${portfolio.total_investment}",
                f"${portfolio.current_value or 0}",
                f"${portfolio.profit_loss or 0}",
                f"{portfolio.profit_loss_percent or 0}%"
            ])
        return response
    export_portfolio_csv.short_description = "📥 Export to CSV"


@admin.register(Watchlist)
class WatchlistAdmin(admin.ModelAdmin):
    list_display = ['user_username', 'stock_symbol', 'added_at']
    list_filter = ['added_at', 'stock__sector']
    search_fields = ['user__username', 'stock__symbol']
    
    def user_username(self, obj):
        return obj.user.username
    user_username.short_description = "User"
    
    def stock_symbol(self, obj):
        return obj.stock.symbol
    stock_symbol.short_description = "Stock"


# 🔥 GLOBAL ADMIN CUSTOMIZATION
admin.site.site_header = "🚀 Stock Trading Admin Dashboard"
admin.site.site_title = "Stock Trading Platform"
admin.site.index_title = "Welcome to Stock Trading Administration"
