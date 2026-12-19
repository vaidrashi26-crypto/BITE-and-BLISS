"""
BITE & BLISS - Root URL Configuration
"""
from django.urls import path, include
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

@api_view(['GET'])
@permission_classes([AllowAny])
def root_health_check(request):
    """API Root & Health Diagnostic Endpoint."""
    return Response({
        "status": "online",
        "service": "BITE & BLISS API Engine",
        "version": "2.0.0",
        "database": "MongoDB Layer Active",
        "endpoints": {
            "authentication": "/api/auth/",
            "health_profile": "/api/profile/",
            "smart_pantry": "/api/pantry/",
            "vision_scan": "/api/vision/",
            "recipes_engine": "/api/recipes/",
            "bliss_ai_copilot": "/api/assistant/",
            "nutrition_tracker": "/api/tracking/"
        }
    })

urlpatterns = [
    path('', root_health_check, name='api_root'),
    path('api/auth/', include('apps.authentication.urls')),
    path('api/profile/', include('apps.profiles.urls')),
    path('api/pantry/', include('apps.pantry.urls')),
    path('api/vision/', include('apps.vision.urls')),
    path('api/recipes/', include('apps.recipes.urls')),
    path('api/assistant/', include('apps.assistant.urls')),
    path('api/tracking/', include('apps.tracking.urls')),
]
