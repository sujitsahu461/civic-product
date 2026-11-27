import os
import sys
from pathlib import Path

from django.core.wsgi import get_wsgi_application

_base_dir = Path(__file__).resolve().parent.parent
os.environ.setdefault("SERVICE_BASE_DIR", str(_base_dir))
os.environ.setdefault("SERVICE_NAME", "notification")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
sys.path.insert(0, str(_base_dir.parent / "common"))

application = get_wsgi_application()
