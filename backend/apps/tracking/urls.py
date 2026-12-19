from django.urls import path
from .views import MealLogView, DailyProgressView

urlpatterns = [
    path('log/', MealLogView.as_view(), name='tracking_log_meal'),
    path('today/', DailyProgressView.as_view(), name='tracking_daily_progress'),
]
