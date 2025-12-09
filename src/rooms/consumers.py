import json 
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import Room, Note
from .serializers import RoomSerializer, NoteSerializer
from django.contrib.auth.models import User
from channels.db import database_sync_to_async

class NotesConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'notes_{self.room_id}'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # Receive message from WebSocket
    async def receive(self, text_data):
        data = json.loads(text_data)
        user_id = data['user_id']
        content = data['content']

        try:
            user = await database_sync_to_async(User.objects.get)(id=user_id)
            room = await database_sync_to_async(Room.objects.get)(id=self.room_id)
        except (User.DoesNotExist, Room.DoesNotExist) as e:
            await self.send(text_data=json.dumps({
                'error': f'User or Room not found: {str(e)}'
            }))
            return

        note = Note(room=room, user=user, content=content)
        await database_sync_to_async(note.save)()

        serialized_note = NoteSerializer(note).data

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'note_message',
                'note': serialized_note
            }
        )
        
        # Receive message from room group
        async def note_message(self, event):
            note = event['note']

            # Send message to WebSocket
            await self.send(text_data=json.dumps({
                'note': note
            }))

        