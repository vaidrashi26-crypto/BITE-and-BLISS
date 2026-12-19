import uuid
import time
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from bite_bliss_backend.database import get_db
from .serializers import PantryItemSerializer, BatchAddPantrySerializer
from .initial_data import PANTRY_CATEGORIES

class PantryListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.user_id
        db = get_db()
        pantry = db.get_collection("pantries").find_one({"user_id": user_id}) or {"items": []}
        return Response({
            "items": pantry.get("items", []),
            "count": len(pantry.get("items", [])),
            "priority_count": sum(1 for i in pantry.get("items", []) if i.get("priority"))
        })

    def post(self, request):
        user_id = request.user.user_id
        db = get_db()
        pantries_col = db.get_collection("pantries")
        pantry = pantries_col.find_one({"user_id": user_id}) or {"items": []}
        items = pantry.get("items", [])

        # Check if batch add or single
        if "items" in request.data:
            serializer = BatchAddPantrySerializer(data=request.data)
            if not serializer.is_valid():
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            new_entries = serializer.validated_data["items"]
        else:
            serializer = PantryItemSerializer(data=request.data)
            if not serializer.is_valid():
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            new_entries = [serializer.validated_data]

        added_items = []
        for entry in new_entries:
            # Check duplicate
            if not any(i.get("name", "").lower() == entry["name"].lower() for i in items):
                item_obj = {
                    "id": f"item_{uuid.uuid4().hex[:8]}",
                    "name": entry["name"].strip(),
                    "priority": entry.get("priority", False),
                    "category": entry.get("category", "Produce"),
                    "amount": entry.get("amount", 1.0),
                    "unit": entry.get("unit", "serving"),
                    "added_at": int(time.time())
                }
                items.append(item_obj)
                added_items.append(item_obj)

        pantries_col.update_one(
            {"user_id": user_id},
            {"$set": {"items": items, "updated_at": int(time.time())}},
            upsert=True
        )

        return Response({
            "message": f"Added {len(added_items)} item(s) to pantry",
            "added": added_items,
            "total_items": len(items)
        }, status=status.HTTP_201_CREATED)


class PantryItemDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, item_id):
        user_id = request.user.user_id
        db = get_db()
        pantries_col = db.get_collection("pantries")
        pantry = pantries_col.find_one({"user_id": user_id}) or {"items": []}
        items = pantry.get("items", [])

        filtered = [i for i in items if i.get("id") != item_id]
        pantries_col.update_one(
            {"user_id": user_id},
            {"$set": {"items": filtered, "updated_at": int(time.time())}}
        )
        return Response({"message": "Item removed from pantry", "remaining": len(filtered)})


class PantryClearView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        user_id = request.user.user_id
        db = get_db()
        db.get_collection("pantries").update_one(
            {"user_id": user_id},
            {"$set": {"items": [], "updated_at": int(time.time())}}
        )
        return Response({"message": "Pantry cleared successfully", "remaining": 0})


class PantryCategoriesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"categories": PANTRY_CATEGORIES})
