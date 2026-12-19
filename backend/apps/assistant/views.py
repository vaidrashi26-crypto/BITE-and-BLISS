import time
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from bite_bliss_backend.database import get_db
from .watchdog import process_culinary_inquiry

class BlissAIChatView(APIView):
    """
    POST: Processes culinary chat inquiries with contextual recipe knowledge
    and deterministic allergy safety interception.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_id = request.user.user_id
        message = request.data.get("message", "").strip()
        recipe_id = request.data.get("recipe_id")

        if not message:
            return Response({"error": "Message is required"}, status=status.HTTP_400_BAD_REQUEST)

        db = get_db()
        profile = db.get_collection("profiles").find_one({"user_id": user_id}) or {}
        
        recipe = None
        if recipe_id:
            recipe = db.get_collection("recipes").find_one({"recipe_id": recipe_id}) or {}
            recipe.pop("_id", None)

        # Run Safety Watchdog & NLP Culinary Processing
        bot_response = process_culinary_inquiry(message, recipe, profile)

        # Store in MongoDB chat history
        chat_entry = {
            "user_id": user_id,
            "recipe_id": recipe_id,
            "user_message": message,
            "ai_response": bot_response["response_text"],
            "is_safety_alert": bot_response["is_safety_alert"],
            "timestamp": int(time.time())
        }
        db.get_collection("chat_history").insert_one(chat_entry)

        return Response({
            "status": "success",
            "message": bot_response["response_text"],
            "is_safety_alert": bot_response["is_safety_alert"],
            "alert_level": bot_response.get("alert_level"),
            "suggested_action": bot_response.get("suggested_action"),
            "timestamp": int(time.time())
        })
