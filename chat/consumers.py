from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async

from .models import Conversation
from .services import create_chat_message, serialize_chat_message, user_can_access_conversation


class NotificationConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.user = self.scope.get('user')

        if not self.user or not self.user.is_authenticated:
            await self.close()
            return

        self.user_group_name = f'user_{self.user.id}_notifications'
        await self.channel_layer.group_add(self.user_group_name, self.channel_name)

        if self.user.is_staff:
            self.staff_group_name = 'staff_notifications'
            await self.channel_layer.group_add(self.staff_group_name, self.channel_name)
        else:
            self.staff_group_name = None

        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'user_group_name'):
            await self.channel_layer.group_discard(self.user_group_name, self.channel_name)

        if getattr(self, 'staff_group_name', None):
            await self.channel_layer.group_discard(self.staff_group_name, self.channel_name)

    async def receive_json(self, content, **kwargs):
        if content.get('type') == 'ping':
            await self.send_json({'type': 'pong'})

    async def notification_message(self, event):
        await self.send_json({
            'type': 'notification',
            'title': event.get('title', 'Notification'),
            'message': event.get('message', ''),
            'url': event.get('url', ''),
            'level': event.get('level', 'info'),
        })


class ChatConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.user = self.scope.get('user')
        self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
        self.room_group_name = f'conversation_{self.conversation_id}'

        if not self.user or not self.user.is_authenticated:
            await self.close()
            return

        if not await self.can_access_conversation():
            await self.close()
            return

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive_json(self, content, **kwargs):
        body = (content.get('message') or '').strip()
        if not body:
            return

        message = await self.create_message(body)
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat.message',
                'message': message,
            },
        )

    async def chat_message(self, event):
        await self.send_json({
            'type': 'chat_message',
            'message': event['message'],
        })

    @database_sync_to_async
    def can_access_conversation(self):
        try:
            conversation = Conversation.objects.get(id=self.conversation_id)
        except Conversation.DoesNotExist:
            return False

        return user_can_access_conversation(self.user, conversation)

    @database_sync_to_async
    def create_message(self, body):
        conversation = Conversation.objects.select_related('customer').get(id=self.conversation_id)
        message = create_chat_message(conversation, self.user, body)
        return serialize_chat_message(message)
