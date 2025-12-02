"""
数据分析模块URL配置
"""
from django.urls import path
from . import views

urlpatterns = [
    path('', views.data_analysis_dashboard, name='data_analysis_dashboard'),
    path('price-trend/', views.price_trend_analysis, name='price_trend_analysis'),
    path('price-alert/', views.price_alert_analysis, name='price_alert_analysis'),
]
