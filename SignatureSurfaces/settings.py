import os

if os.environ.get('env') == 'docker':
    from .env_settings.docker import *
else:
    from .env_settings.local import *
