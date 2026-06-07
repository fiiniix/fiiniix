from django.contrib import admin

from .models import ChatMessage, Conversation


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'assigned_staff', 'subject', 'is_closed', 'updated_at')
    list_filter = ('is_closed', 'created_at', 'updated_at')
    search_fields = ('customer__email', 'customer__first_name', 'customer__last_name', 'subject')


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'conversation', 'sender', 'created_at', 'is_read_by_customer', 'is_read_by_staff')
    list_filter = ('is_read_by_customer', 'is_read_by_staff', 'created_at')
    search_fields = ('body', 'sender__email', 'conversation__customer__email')
