import time
import uuid
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from bite_bliss_backend.database import get_db
from .engine import evaluate_and_rank_recipes, scale_recipe_servings
from .serializers import RecipeScaleSerializer, RecipeGenerateQuerySerializer

class RecipeGenerateView(APIView):
    """
    POST: Evaluates active pantry assets against recipe catalog, filters allergens,
    and returns ranked personalized recipes.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_id = request.user.user_id
        db = get_db()
        
        profile = db.get_collection("profiles").find_one({"user_id": user_id}) or {}
        pantry = db.get_collection("pantries").find_one({"user_id": user_id}) or {"items": []}
        pantry_items = pantry.get("items", [])

        recipes_col = db.get_collection("recipes")
        raw_recipes = list(recipes_col.find())
        for r in raw_recipes:
            r.pop("_id", None)

        ranked = evaluate_and_rank_recipes(
            all_recipes=raw_recipes,
            pantry_items=pantry_items,
            profile=profile
        )

        filter_tag = request.data.get("filter", "all")
        if filter_tag == "high-pro":
            ranked = [r for r in ranked if r.get("macros_per_serving", {}).get("protein_g", 0) >= 25]
        elif filter_tag == "fast":
            ranked = [r for r in ranked if (r.get("prep_time_minutes", 0) + r.get("cook_time_minutes", 0)) <= 25]

        return Response({
            "status": "success",
            "pantry_items_used_count": len(pantry_items),
            "safety_profile_active": {
                "excluded_allergens": profile.get("allergies", []),
                "target_conditions": profile.get("conditions", [])
            },
            "total_recipes_matched": len(ranked),
            "recipes": ranked
        })


class RecipeDetailView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, recipe_id):
        db = get_db()
        recipe = db.get_collection("recipes").find_one({"recipe_id": recipe_id})
        if not recipe:
            return Response({"error": "Recipe not found"}, status=status.HTTP_404_NOT_FOUND)
        recipe.pop("_id", None)
        return Response(recipe)


class RecipeScaleView(APIView):
    """
    POST: Scales serving sizes and recalculates all ingredient amounts and total batch macros.
    """
    permission_classes = [AllowAny]

    def post(self, request, recipe_id):
        serializer = RecipeScaleSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        new_servings = serializer.validated_data["servings"]
        db = get_db()
        recipe = db.get_collection("recipes").find_one({"recipe_id": recipe_id})
        if not recipe:
            return Response({"error": "Recipe not found"}, status=status.HTTP_404_NOT_FOUND)
        recipe.pop("_id", None)

        scaled = scale_recipe_servings(recipe, new_servings)
        return Response(scaled)


class FamousRecipesView(APIView):
    """
    GET: Returns community-famous recipes with star ratings, review counts,
    dietary certification tags, and top reviews.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        db = get_db()
        recipes_col = db.get_collection("recipes")
        recipes = list(recipes_col.find())
        for r in recipes:
            r.pop("_id", None)

        # Optional filter by rating or diet tag
        diet_filter = request.query_params.get("diet")
        min_rating = request.query_params.get("min_rating")

        if diet_filter:
            recipes = [r for r in recipes if diet_filter in r.get("diet_tags", []) or diet_filter in r.get("condition_suitability", [])]
        if min_rating:
            try:
                min_r = float(min_rating)
                recipes = [r for r in recipes if r.get("rating", 0) >= min_r]
            except ValueError:
                pass

        # Sort by rating and reviews count
        recipes = sorted(recipes, key=lambda x: (x.get("rating", 0), x.get("reviews_count", 0)), reverse=True)

        return Response({
            "status": "success",
            "count": len(recipes),
            "famous_recipes": recipes
        })


class RecipeReviewCreateView(APIView):
    """
    POST: Submits a new user review with rating, allergy safety verification, and comment.
    """
    permission_classes = [AllowAny]

    def post(self, request, recipe_id):
        user_name = request.data.get("user_name", "Home Cook")
        user_avatar = request.data.get("user_avatar", "👨‍🍳")
        rating = float(request.data.get("rating", 5))
        comment = request.data.get("comment", "").strip()
        allergy_safe_rating = request.data.get("allergy_safe_rating", True)

        if not comment:
            return Response({"error": "Review comment cannot be empty."}, status=status.HTTP_400_BAD_REQUEST)

        rating = max(1.0, min(5.0, rating))

        db = get_db()
        recipes_col = db.get_collection("recipes")
        recipe = recipes_col.find_one({"recipe_id": recipe_id})
        if not recipe:
            return Response({"error": "Recipe not found"}, status=status.HTTP_404_NOT_FOUND)

        new_review = {
            "review_id": f"rev_{uuid.uuid4().hex[:8]}",
            "user_name": user_name,
            "user_avatar": user_avatar,
            "rating": rating,
            "date": "Just now",
            "comment": comment,
            "verified_cook": True,
            "allergy_safe_certified": allergy_safe_rating,
            "timestamp": int(time.time())
        }

        # Update recipe review list and recalculate average rating
        current_reviews = recipe.get("reviews", [])
        current_count = recipe.get("reviews_count", len(current_reviews))
        new_count = current_count + 1
        current_avg = recipe.get("rating", 4.9)
        new_avg = round(((current_avg * current_count) + rating) / new_count, 2)

        recipes_col.update_one(
            {"recipe_id": recipe_id},
            {
                "$push": {"reviews": new_review},
                "$set": {
                    "rating": new_avg,
                    "reviews_count": new_count
                }
            }
        )

        return Response({
            "message": "Review submitted successfully! Thank you for helping the BITE & BLISS community.",
            "review": new_review,
            "updated_recipe_rating": new_avg,
            "total_reviews": new_count
        }, status=status.HTTP_201_CREATED)
