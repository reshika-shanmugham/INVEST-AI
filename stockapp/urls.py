# C:\Mikky\stockapp\urls.py - COMPLETE FILE
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from stocks import views  # For signup

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('stocks.urls')),  # Your stocks app
    
    # 🔥 AUTHENTICATION URLS (project level):
    path('accounts/login/', auth_views.LoginView.as_view(
        template_name='registration/login.html'
    ), name='account_login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(next_page='/'), name='account_logout'),
    path('signup/', views.signup, name='signup'),
]
