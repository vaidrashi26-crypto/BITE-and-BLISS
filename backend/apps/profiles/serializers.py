from rest_framework import serializers

class MacroTargetsSerializer(serializers.Serializer):
    calories = serializers.IntegerField(default=2000)
    protein_g = serializers.IntegerField(default=130)
    carbs_g = serializers.IntegerField(default=180)
    fats_g = serializers.IntegerField(default=65)
    fiber_target_g = serializers.IntegerField(default=28)
    sodium_limit_mg = serializers.IntegerField(default=2300)

class ProfileUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120, required=False)
    age = serializers.IntegerField(required=False, min_value=12, max_value=120)
    gender = serializers.CharField(max_length=20, required=False, default="female")
    activity_level = serializers.ChoiceField(
        choices=["Light", "Moderate", "High"], required=False, default="Moderate"
    )
    goals = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    conditions = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    allergies = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    diet_style = serializers.CharField(max_length=50, required=False, default="Mediterranean")
    cuisines = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    cooking_skill = serializers.CharField(max_length=50, required=False, default="Intermediate")
    meal_prep_cadence = serializers.CharField(max_length=50, required=False, default="Daily Fresh")
    macro_targets = MacroTargetsSerializer(required=False)

class MacroCalculateRequestSerializer(serializers.Serializer):
    age = serializers.IntegerField(default=29)
    gender = serializers.CharField(default="female")
    activity_level = serializers.CharField(default="Moderate")
    goals = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    conditions = serializers.ListField(child=serializers.CharField(), required=False, default=list)
