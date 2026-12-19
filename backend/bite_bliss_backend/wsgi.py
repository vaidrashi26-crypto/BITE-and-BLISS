"""
WSGI config for BITE & BLISS project.
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bite_bliss_backend.settings')
application = get_wsgi_application()
