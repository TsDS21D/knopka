import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from channels.security.websocket import AllowedHostsOriginValidator
import counter.routing

# Определяем настройки для production
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'knopka.settings')

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AllowedHostsOriginValidator(
        AuthMiddlewareStack(
            URLRouter(
                counter.routing.websocket_urlpatterns
            )
        )
    ),
})