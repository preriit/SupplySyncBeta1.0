from .base import *

ALLOWED_HOSTS = ['signaturesurfaces.digibrew.in', 'localhost', '127.0.0.1', 'inventory.digibrew.in', '*.supplysync.in',
                 'www.supplysync.in']
STATIC_ROOT = os.path.join(BASE_DIR, "../staticfiles")

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'signaturesurfaces',
        'USER': 'signaturesurfaces',
        'PASSWORD': 'signatureSurfaces',
        'HOST': '127.0.0.1',
        'PORT': '5432',
    },

    # 'cassandra': {
    #     'ENGINE': 'django_cassandra_engine',
    #     'NAME': 'digibrew',
    #     'HOST': '127.0.0.1',
    #     'USER': 'digibrew',
    #     'OPTIONS': {
    #         'replication': {
    #             'strategy_class': 'SimpleStrategy',
    #             'replication_factor': 3,
    #             'protocol_version': 5,
    #         },
    #     },
    # }
}

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/", # Local Link provided by the redis-server command
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        }
    }
}
