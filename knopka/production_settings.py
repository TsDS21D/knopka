import os
from .settings import *

# Production settings
DEBUG = False
ALLOWED_HOSTS = ['pechatkatalogov.ru', 'www.pechatkatalogov.ru']

# Channel layers for production
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            "hosts": [('unix:///home/u35459/redis.socket',)],
        },
    },
}

# Security settings
SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Static files
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')