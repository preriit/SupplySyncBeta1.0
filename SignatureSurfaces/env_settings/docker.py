from .base import *

ALLOWED_HOSTS = ['*']

DEBUG = False

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'digibrew',
        'USER': 'digibrew',
        'PASSWORD': '',
        'HOST': 'host.docker.internal',
        'PORT': '5432',
    },
    'cassandra': {
        'ENGINE': 'django_cassandra_engine',
        'NAME': 'digibrew',
        'HOST': 'host.docker.internal',
        'USER': 'digibrew',
        'OPTIONS': {
            'replication': {
                'strategy_class': 'SimpleStrategy',
                'replication_factor': 3,
                'protocol_version': 5,
            },
        },
    }
}
