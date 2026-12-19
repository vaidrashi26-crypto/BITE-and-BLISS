from django.urls import path
from .views import ProfileDetailView, MacroCalculatorView

urlpatterns = [
    path('', ProfileDetailView.as_view(), name='profile_detail'),
    path('calculate-macros/', MacroCalculatorView.as_view(), name='profile_calculate_macros'),
]
