from django.contrib import admin
from .models import AIConversation, AIMessage, StockInsight, AIRecommendation


@admin.register(AIConversation)
class AIConversationAdmin(admin.ModelAdmin):
    list_display = ['user', 'session_id', 'created_at', 'updated_at', 'is_active']
    list_filter = ['is_active', 'created_at']
    search_fields = ['user__username', 'session_id']


@admin.register(AIMessage)
class AIMessageAdmin(admin.ModelAdmin):
    list_display = ['conversation', 'role', 'timestamp']
    list_filter = ['role', 'timestamp']
    search_fields = ['content']


@admin.register(StockInsight)
class StockInsightAdmin(admin.ModelAdmin):
    list_display = ['stock', 'insight_type', 'confidence_level', 'source_model', 'created_at']
    list_filter = ['insight_type', 'source_model', 'is_actionable']
    search_fields = ['stock__symbol', 'title']


@admin.register(AIRecommendation)
class AIRecommendationAdmin(admin.ModelAdmin):
    list_display = ['user', 'stock', 'recommendation_type', 'confidence_score', 'status', 'created_at']
    list_filter = ['recommendation_type', 'status', 'risk_level', 'time_horizon']
    search_fields = ['user__username', 'stock__symbol']