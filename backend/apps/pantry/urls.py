from django.urls import path
from .views import PantryListView, PantryItemDeleteView, PantryClearView, PantryCategoriesView

urlpatterns = [
    path('', PantryListView.as_view(), name='pantry_list_add'),
    path('clear/', PantryClearView.as_view(), name='pantry_clear'),
    path('categories/', PantryCategoriesView.as_view(), name='pantry_categories'),
    path('items/<str:item_id>/', PantryItemDeleteView.as_view(), name='pantry_item_delete'),
]
