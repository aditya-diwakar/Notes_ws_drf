from django.urls import path
from .views import add_note, create_room   ,login,register

urlpatterns = [
    path('rooms/', create_room, name='create_room'),
    path('rooms/<int:room_id>/notes/', add_note, name='add_note'),
    path('login/',login , name='login'),
    path('register/',register , name='register'),
]
