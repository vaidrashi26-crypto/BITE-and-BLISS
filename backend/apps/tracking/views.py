import time
import datetime
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from bite_bliss_backend.database import get_db
from .serializers import MealLogSerializer

class MealLogView(APIView):
    """
    GET: Retrieves meal logs for a date.
    POST: Logs a prepared meal ("I Cooked This").
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.user_id
        target_date = request.query_params.get("date") or datetime.date.today().isoformat()
        db = get_db()
        logs = list(db.get_collection("meal_logs").find({"user_id": user_id, "date": target_date}))
        for log in logs:
            log.pop("_id", None)
        return Response({"date": target_date, "logs": logs, "total_meals": len(logs)})

    def post(self, request):
        user_id = request.user.user_id
        serializer = MealLogSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        entry = serializer.validated_data
        entry["user_id"] = user_id
        entry["date"] = entry.get("date") or datetime.date.today().isoformat()
        entry["timestamp"] = int(time.time())

        db = get_db()
        db.get_collection("meal_logs").insert_one(entry)
        entry.pop("_id", None)

        return Response({
            "message": "Meal logged to nutrition journal",
            "entry": entry
        }, status=status.HTTP_201_CREATED)


class DailyProgressView(APIView):
    """
    GET: Aggregates daily macro intake against profile targets.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.user_id
        target_date = request.query_params.get("date") or datetime.date.today().isoformat()
        db = get_db()

        profile = db.get_collection("profiles").find_one({"user_id": user_id}) or {}
        targets = profile.get("macro_targets") or {
            "calories": 2050,
            "protein_g": 135,
            "carbs_g": 180,
            "fats_g": 68
        }

        logs = list(db.get_collection("meal_logs").find({"user_id": user_id, "date": target_date}))
        cals_consumed = sum(l.get("calories", 0) for l in logs)
        pro_consumed = sum(l.get("protein_g", 0) for l in logs)
        carbs_consumed = sum(l.get("carbs_g", 0) for l in logs)
        fats_consumed = sum(l.get("fats_g", 0) for l in logs)

        def pct(actual, target):
            return min(150, int(round((actual / max(1, target)) * 100)))

        return Response({
            "date": target_date,
            "targets": targets,
            "consumed": {
                "calories": cals_consumed,
                "protein_g": pro_consumed,
                "carbs_g": carbs_consumed,
                "fats_g": fats_consumed,
            },
            "percentages": {
                "calories": pct(cals_consumed, targets.get("calories", 2050)),
                "protein": pct(pro_consumed, targets.get("protein_g", 135)),
                "carbs": pct(carbs_consumed, targets.get("carbs_g", 180)),
                "fats": pct(fats_consumed, targets.get("fats_g", 68))
            },
            "meals_logged_today": len(logs)
        })
