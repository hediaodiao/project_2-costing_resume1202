"""
用户账户URL配置
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import register_view, CustomLoginView, custom_logout_view, profile_view
# from .views import UserViewSet, UserProfileViewSet, register_view, CustomLoginView, custom_logout_view, profile_view
# from . import views

urlpatterns = [
    path('login/', CustomLoginView.as_view(), name='login'),
    path('register/', register_view, name='register'),
    path('logout/', custom_logout_view, name='logout'),
    path('profile/', profile_view, name='profile'),
]