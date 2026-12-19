from rest_framework import serializers

class RecipeScaleSerializer(serializers.Serializer):
    servings = serializers.IntegerField(min_value=1, max_value=16, default=2)

class RecipeGenerateQuerySerializer(serializers.Serializer):
    filter = serializers.ChoiceField(
        choices=["all", "high-pro", "fast", "low-gi"],
        required=False,
        default="all"
    )
