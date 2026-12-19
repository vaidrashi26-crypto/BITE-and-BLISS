import time
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from bite_bliss_backend.database import get_db
from .serializers import ProfileUpdateSerializer, MacroCalculateRequestSerializer
from .services import calculate_daily_macro_blueprint

class ProfileDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.user_id
        db = get_db()
        profile = db.get_collection("profiles").find_one({"user_id": user_id}) or {}
        profile.pop("_id", None)
        return Response(profile)

    def put(self, request):
        user_id = request.user.user_id
        serializer = ProfileUpdateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        
        # Auto-compute macros if not provided
        if "macro_targets" not in data or not data["macro_targets"]:
            data["macro_targets"] = calculate_daily_macro_blueprint(
                age=data.get("age", 29),
                activity_level=data.get("activity_level", "Moderate"),
                goals=data.get("goals", []),
                conditions=data.get("conditions", [])
            )

        data["onboarding_completed"] = True
        data["updated_at"] = int(time.time())

        db = get_db()
        db.get_collection("profiles").update_one(
            {"user_id": user_id},
            {"$set": data},
            upsert=True
        )

        updated_doc = db.get_collection("profiles").find_one({"user_id": user_id}) or {}
        updated_doc.pop("_id", None)
        return Response({
            "message": "Health Profile and Safety Guardrails updated successfully",
            "profile": updated_doc
        })


class MacroCalculatorView(APIView):
    """Stand-alone calculation engine for previewing macro blueprints before saving."""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = MacroCalculateRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        res = calculate_daily_macro_blueprint(
            age=serializer.validated_data.get("age", 29),
            gender=serializer.validated_data.get("gender", "female"),
            activity_level=serializer.validated_data.get("activity_level", "Moderate"),
            goals=serializer.validated_data.get("goals", []),
            conditions=serializer.validated_data.get("conditions", [])
        )
        return Response(res)
