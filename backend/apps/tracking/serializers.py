from rest_framework import serializers

class MealLogSerializer(serializers.Serializer):
    recipe_id = serializers.CharField(max_length=100)
    recipe_title = serializers.CharField(max_length=200)
    calories = serializers.IntegerField(min_value=1)
    protein_g = serializers.IntegerField(min_value=0)
    carbs_g = serializers.IntegerField(min_value=0)
    fats_g = serializers.IntegerField(min_value=0)
    servings_eaten = serializers.FloatField(default=1.0)
    date = serializers.CharField(max_length=10, required=False)  # Format: YYYY-MM-DD
