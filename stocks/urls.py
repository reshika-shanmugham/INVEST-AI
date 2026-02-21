from django.urls import path
from . import views

app_name = 'stocks'  # Add namespace

urlpatterns = [
    path('', views.home, name='home'),
    path('stocks/', views.stock_list, name='stock_list'),
    path('stock/<str:symbol>/', views.stock_detail, name='stock_detail'),
    
    # ✅ FIXED WATCHLIST URLS
    path('watchlist/', views.watchlist, name='watchlist'),
    path('toggle-watchlist/', views.toggle_watchlist, name='toggle_watchlist'),
    path('watchlist/remove/', views.watchlist_remove, name='watchlist_remove'),
  # ✅ CORRECT!
    path('toggle-watchlist/', views.toggle_watchlist, name='toggle_watchlist'),
    path('watchlist/', views.watchlist, name='watchlist'),
    path('watchlist/remove/', views.watchlist_remove, name='watchlist_remove'),
    
    # 📈 Chart APIs (FIXES 404 errors)
    path('stock/<str:symbol>/chart/', views.stock_chart_data, name='stock_chart_data'),
    path('api/stocks/<str:symbol>/predictions/', views.stock_predictions, name='stock_predictions'),
    
    path('portfolio/', views.portfolio, name='portfolio'),
    
    # APIs
    path('api/chart/<str:symbol>/', views.stock_chart_data, name='stock_chart_data'),
    path('api/predictions/<str:symbol>/', views.stock_predictions, name='stock_predictions'),
    path('api/search/', views.search_stocks, name='search_stocks'),
    path('signup/', views.signup, name='signup'),
    path('logout/', views.logout_view, name='logout'),

]
