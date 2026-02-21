from django.db import models
from stocks.models import Stock
import json


class StockPrediction(models.Model):
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='predictions')
    model_type = models.CharField(max_length=50)  # LSTM, XGBoost, etc.
    prediction_date = models.DateField()
    predicted_price = models.DecimalField(max_digits=15, decimal_places=4)
    confidence = models.DecimalField(max_digits=5, decimal_places=2)  # Confidence score 0-100
    features_used = models.JSONField(default=dict)  # Features used for prediction
    prediction_horizon = models.IntegerField()  # Days ahead
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-prediction_date', '-created_at']
        indexes = [
            models.Index(fields=['stock', '-prediction_date']),
        ]

    def __str__(self):
        return f"{self.stock.symbol} - {self.model_type} - {self.predicted_price}"


class AnomalyDetection(models.Model):
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='anomalies')
    detection_date = models.DateTimeField()
    anomaly_type = models.CharField(max_length=50)  # Price spike, Volume spike, etc.
    severity = models.CharField(max_length=20)  # Low, Medium, High
    description = models.TextField()
    actual_price = models.DecimalField(max_digits=15, decimal_places=4)
    expected_price = models.DecimalField(max_digits=15, decimal_places=4)
    deviation_percent = models.DecimalField(max_digits=10, decimal_places=2)
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-detection_date']

    def __str__(self):
        return f"{self.stock.symbol} - {self.anomaly_type} - {self.severity}"


class StockCluster(models.Model):
    cluster_id = models.IntegerField()
    cluster_name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    characteristics = models.JSONField(default=dict)  # Cluster characteristics
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['cluster_id']

    def __str__(self):
        return f"Cluster {self.cluster_id} - {self.cluster_name}"


class StockClusterAssignment(models.Model):
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='cluster_assignments')
    cluster = models.ForeignKey(StockCluster, on_delete=models.CASCADE, related_name='stocks')
    distance_to_center = models.DecimalField(max_digits=10, decimal_places=4)
    confidence_score = models.DecimalField(max_digits=5, decimal_places=2)
    assigned_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['stock', 'cluster']
        ordering = ['-assigned_at']

    def __str__(self):
        return f"{self.stock.symbol} - Cluster {self.cluster.cluster_id}"


class TechnicalIndicators(models.Model):
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='indicators')
    date = models.DateField()
    rsi = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    macd = models.DecimalField(max_digits=15, decimal_places=4, null=True)
    macd_signal = models.DecimalField(max_digits=15, decimal_places=4, null=True)
    bollinger_upper = models.DecimalField(max_digits=15, decimal_places=4, null=True)
    bollinger_lower = models.DecimalField(max_digits=15, decimal_places=4, null=True)
    bollinger_middle = models.DecimalField(max_digits=15, decimal_places=4, null=True)
    moving_average_20 = models.DecimalField(max_digits=15, decimal_places=4, null=True)
    moving_average_50 = models.DecimalField(max_digits=15, decimal_places=4, null=True)
    moving_average_200 = models.DecimalField(max_digits=15, decimal_places=4, null=True)
    volume_ma = models.BigIntegerField(null=True)
    atr = models.DecimalField(max_digits=15, decimal_places=4, null=True)  # Average True Range
    
    class Meta:
        unique_together = ['stock', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.stock.symbol} - {self.date}"