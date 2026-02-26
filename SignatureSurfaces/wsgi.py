"""
WSGI config for SignatureSurfaces project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/4.1/howto/deployment/wsgi/
"""

import newrelic.agent
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent
newrelic.agent.initialize(os.path.join(BASE_DIR, 'newrelic.ini'))
newrelic.agent.register_application()

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'SignatureSurfaces.settings')

application = get_wsgi_application()
