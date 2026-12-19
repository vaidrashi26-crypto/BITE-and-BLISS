from rest_framework import serializers

class PantryItemSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150)
    priority = serializers.BooleanField(default=False)
    category = serializers.CharField(max_length=60, default="Produce")
    amount = serializers.FloatField(required=False, default=1.0)
    unit = serializers.CharField(max_length=30, required=False, default="serving")

class BatchAddPantrySerializer(serializers.Serializer):
    items = serializers.ListField(child=PantryItemSerializer())
