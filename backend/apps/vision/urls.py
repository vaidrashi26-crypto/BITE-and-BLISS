from django.urls import path
from .views import VisionScanView

urlpatterns = [
    path('scan/', VisionScanView.as_view(), name='vision_scan'),
]
