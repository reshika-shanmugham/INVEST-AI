from django.contrib import admin
from .models import StockPrediction, AnomalyDetection, StockCluster, StockClusterAssignment, TechnicalIndicators


@admin.register(StockPrediction)
class StockPredictionAdmin(admin.ModelAdmin):
    list_display = ['stock', 'model_type', 'prediction_date', 'predicted_price', 'confidence']
    list_filter = ['model_type', 'prediction_date', 'is_active']
    search_fields = ['stock__symbol']


@admin.register(AnomalyDetection)
class AnomalyDetectionAdmin(admin.ModelAdmin):
    list_display = ['stock', 'detection_date', 'anomaly_type', 'severity', 'deviation_percent']
    list_filter = ['anomaly_type', 'severity', 'is_resolved']
    search_fields = ['stock__symbol']


@admin.register(StockCluster)
class StockClusterAdmin(admin.ModelAdmin):
    list_display = ['cluster_id', 'cluster_name']
    list_filter = ['cluster_id']
    search_fields = ['cluster_name']


@admin.register(StockClusterAssignment)
class StockClusterAssignmentAdmin(admin.ModelAdmin):
    list_display = ['stock', 'cluster', 'distance_to_center', 'confidence_score']
    list_filter = ['cluster', 'assigned_at']
    search_fields = ['stock__symbol']


@admin.register(TechnicalIndicators)
class TechnicalIndicatorsAdmin(admin.ModelAdmin):
    list_display = ['stock', 'date', 'rsi', 'macd', 'moving_average_20', 'moving_average_50']
    list_filter = ['stock', 'date']
    search_fields = ['stock__symbol']