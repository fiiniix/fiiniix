from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Conversation(models.Model):
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='customer_conversations',
        on_delete=models.CASCADE,
    )
    assigned_staff = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='staff_conversations',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )
    subject = models.CharField(max_length=160, default='Customer support')
    is_closed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-updated_at',)

    def __str__(self):
        return f"{self.customer.email} - {self.subject}"

    def get_absolute_url(self):
        return reverse('chat:conversation_detail', args=[self.id])

    def get_customer_url(self):
        return reverse('chat:customer_chat')

    def get_staff_url(self):
        return reverse('chat:conversation_detail', args=[self.id])


class ChatMessage(models.Model):
    conversation = models.ForeignKey(
        Conversation,
        related_name='messages',
        on_delete=models.CASCADE,
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='chat_messages',
        on_delete=models.CASCADE,
    )
    body = models.TextField(blank=True, default='')
    audio_file = models.FileField(upload_to='chat_audio/', blank=True, null=True)
    is_read_by_customer = models.BooleanField(default=False)
    is_read_by_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ('created_at',)

    def __str__(self):
        desc = self.body[:40] if self.body else '[voice message]'
        return f"{self.sender.email}: {desc}"
