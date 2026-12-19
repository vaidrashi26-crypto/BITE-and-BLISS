import uuid
import time
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from bite_bliss_backend.database import get_db
from bite_bliss_backend.security import hash_password, verify_password, create_jwt_token
from .serializers import RegisterSerializer, LoginSerializer

class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data['email'].lower()
        password = serializer.validated_data['password']
        name = serializer.validated_data.get('name', '')

        db = get_db()
        users_col = db.get_collection("users")
        
        # Check if already exists
        if users_col.find_one({"email": email}):
            return Response(
                {"error": "An account with this email address already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )

        user_id = str(uuid.uuid4())
        user_doc = {
            "user_id": user_id,
            "email": email,
            "password_hash": hash_password(password),
            "created_at": int(time.time()),
            "is_guest": False
        }
        users_col.insert_one(user_doc)

        # Initialize empty profile & pantry documents in MongoDB
        db.get_collection("profiles").insert_one({
            "user_id": user_id,
            "name": name or email.split("@")[0].title(),
            "onboarding_completed": False,
            "created_at": int(time.time())
        })
        db.get_collection("pantries").insert_one({
            "user_id": user_id,
            "items": [],
            "updated_at": int(time.time())
        })

        token = create_jwt_token({"user_id": user_id, "email": email, "is_guest": False})
        return Response({
            "message": "User registered successfully",
            "token": token,
            "user": {
                "user_id": user_id,
                "email": email,
                "name": name or email.split("@")[0].title(),
                "onboarding_completed": False
            }
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data['email'].lower()
        password = serializer.validated_data['password']

        db = get_db()
        user_doc = db.get_collection("users").find_one({"email": email})
        if not user_doc or not verify_password(password, user_doc.get("password_hash", "")):
            return Response(
                {"error": "Invalid email or password credentials."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        user_id = user_doc["user_id"]
        profile_doc = db.get_collection("profiles").find_one({"user_id": user_id}) or {}

        token = create_jwt_token({"user_id": user_id, "email": email, "is_guest": False})
        return Response({
            "token": token,
            "user": {
                "user_id": user_id,
                "email": email,
                "name": profile_doc.get("name", email.split("@")[0].title()),
                "onboarding_completed": profile_doc.get("onboarding_completed", False)
            }
        })


class GuestSessionView(APIView):
    """Provisions a temporary local sandbox session so users can try immediately."""
    permission_classes = [AllowAny]

    def post(self, request):
        guest_id = f"guest_{uuid.uuid4().hex[:12]}"
        email = f"{guest_id}@guest.bitebliss.ai"

        db = get_db()
        db.get_collection("users").insert_one({
            "user_id": guest_id,
            "email": email,
            "is_guest": True,
            "created_at": int(time.time())
        })
        db.get_collection("profiles").insert_one({
            "user_id": guest_id,
            "name": "Guest Chef",
            "onboarding_completed": True,
            "allergies": ["tree_nuts", "dairy"],
            "conditions": ["pcos"],
            "goals": ["muscle_gain", "glucose_balance"],
            "macro_targets": {
                "calories": 2050,
                "protein_g": 135,
                "carbs_g": 180,
                "fats_g": 68
            }
        })
        # Prepopulate default pantry assets for guest
        db.get_collection("pantries").insert_one({
            "user_id": guest_id,
            "items": [
                {"id": "ing_1", "name": "Wild Salmon", "priority": False, "category": "Proteins"},
                {"id": "ing_2", "name": "Organic Quinoa", "priority": False, "category": "Grains"},
                {"id": "ing_3", "name": "Hass Avocado", "priority": False, "category": "Produce"},
                {"id": "ing_4", "name": "Baby Spinach", "priority": True, "category": "Produce"},
                {"id": "ing_5", "name": "Cold-Pressed Olive Oil", "priority": False, "category": "Pantry Staples"},
            ],
            "updated_at": int(time.time())
        })

        token = create_jwt_token({"user_id": guest_id, "email": email, "is_guest": True})
        return Response({
            "message": "Guest sandbox created",
            "token": token,
            "user": {
                "user_id": guest_id,
                "name": "Guest Chef",
                "is_guest": True,
                "onboarding_completed": True
            }
        })


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.user_id
        db = get_db()
        profile_doc = db.get_collection("profiles").find_one({"user_id": user_id}) or {}
        # Remove MongoDB internal BSON _id for clean JSON
        profile_doc.pop("_id", None)
        return Response({
            "user_id": user_id,
            "email": request.user.email,
            "profile": profile_doc
        })
