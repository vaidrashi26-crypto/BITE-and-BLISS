from django.urls import path
from .views import (
    RecipeGenerateView,
    RecipeDetailView,
    RecipeScaleView,
    FamousRecipesView,
    RecipeReviewCreateView
)

urlpatterns = [
    path('generate/', RecipeGenerateView.as_view(), name='recipes_generate'),
    path('famous/', FamousRecipesView.as_view(), name='recipes_famous'),
    path('<str:recipe_id>/', RecipeDetailView.as_view(), name='recipe_detail'),
    path('<str:recipe_id>/scale/', RecipeScaleView.as_view(), name='recipe_scale'),
    path('<str:recipe_id>/reviews/', RecipeReviewCreateView.as_view(), name='recipe_add_review'),
]
