from django.urls import path
from .views import RegisterView, LoginView, GuestSessionView, MeView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='auth_register'),
    path('login/', LoginView.as_view(), name='auth_login'),
    path('guest/', GuestSessionView.as_view(), name='auth_guest'),
    path('me/', MeView.as_view(), name='auth_me'),
]
