from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import api_views

router = DefaultRouter()
router.register(r'stocks', api_views.StockViewSet, basename='stock')
router.register(r'watchlist', api_views.WatchlistViewSet, basename='watchlist')
router.register(r'portfolio', api_views.PortfolioViewSet, basename='portfolio')
router.register(r'market', api_views.MarketDataViewSet, basename='market')

urlpatterns = [
    path('', include(router.urls)),
]