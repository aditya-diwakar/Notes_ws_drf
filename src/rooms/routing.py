from django.urls import path
from .consumers import NotesConsumer

websocket_urlpatterns = [
    path('ws/rooms/<room_id>/', NotesConsumer.as_asgi()),
]

