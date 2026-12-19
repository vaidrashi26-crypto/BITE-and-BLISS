import base64
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .detector import analyze_kitchen_image

class VisionScanView(APIView):
    """
    POST: Uploads an image file or base64 image data and runs the VisionScan detector.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        image_bytes = None
        file_name = "upload.jpg"

        if "image" in request.FILES:
            uploaded_file = request.FILES["image"]
            file_name = uploaded_file.name
            image_bytes = uploaded_file.read()
        elif "image_base64" in request.data:
            try:
                raw_b64 = request.data["image_base64"]
                if "," in raw_b64:
                    raw_b64 = raw_b64.split(",")[1]
                image_bytes = base64.b64decode(raw_b64)
            except Exception as e:
                return Response(
                    {"error": f"Invalid base64 image payload: {str(e)}"},
                    status=status.HTTP_400_BAD_REQUEST
                )

        detected_ingredients = analyze_kitchen_image(image_bytes=image_bytes, file_name=file_name)
        
        return Response({
            "status": "success",
            "message": f"Successfully identified {len(detected_ingredients)} shelf assets",
            "detected_ingredients": detected_ingredients,
            "requires_user_confirmation": True
        })
