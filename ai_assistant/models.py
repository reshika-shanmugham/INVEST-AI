from django.db import models
from django.contrib.auth.models import User
from stocks.models import Stock
import json


class AIConversation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_conversations')
    session_id = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    context_data = models.JSONField(default=dict)  # Stores conversation context
    
    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"Session {self.session_id} - {self.user.username}"


class AIMessage(models.Model):
    conversation = models.ForeignKey(AIConversation, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=20)  # 'user', 'assistant', 'system'
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    related_stocks = models.ManyToManyField(Stock, blank=True)
    metadata = models.JSONField(default=dict)  # Additional data like confidence, sources
    
    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"{self.role} - {self.conversation.session_id}"


class StockInsight(models.Model):
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='insights')
    insight_type = models.CharField(max_length=50)  # 'prediction', 'analysis', 'recommendation'
    title = models.CharField(max_length=200)
    content = models.TextField()
    confidence_level = models.DecimalField(max_digits=5, decimal_places=2)  # 0-100
    source_model = models.CharField(max_length=50)  # LSTM, XGBoost, AI Assistant
    related_data = models.JSONField(default=dict)  # Supporting data and metrics
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    is_actionable = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.stock.symbol} - {self.insight_type}"


class AIRecommendation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recommendations')
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='recommendations')
    recommendation_type = models.CharField(max_length=20)  # 'BUY', 'SELL', 'HOLD'
    target_price = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    stop_loss = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    confidence_score = models.DecimalField(max_digits=5, decimal_places=2)  # 0-100
    reasoning = models.TextField()
    time_horizon = models.CharField(max_length=20)  # 'SHORT', 'MEDIUM', 'LONG'
    risk_level = models.CharField(max_length=20)  # 'LOW', 'MEDIUM', 'HIGH'
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, default='PENDING')  # 'PENDING', 'ACCEPTED', 'REJECTED', 'EXPIRED'
    
    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.stock.symbol} - {self.recommendation_type}"