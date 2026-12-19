from django.urls import path
from .views import BlissAIChatView

urlpatterns = [
    path('chat/', BlissAIChatView.as_view(), name='assistant_chat'),
]
