from chat.notifications import notify_staff, notify_user

from .models import ChatMessage, Conversation


def user_can_access_conversation(user, conversation):
    return user.is_staff or conversation.customer_id == user.id


def create_chat_message(conversation, sender, body='', audio_file=None):
    if sender.is_staff and not conversation.assigned_staff_id:
        conversation.assigned_staff = sender
        conversation.save(update_fields=['assigned_staff', 'updated_at'])
    else:
        conversation.save(update_fields=['updated_at'])

    message = ChatMessage.objects.create(
        conversation=conversation,
        sender=sender,
        body=body or '',
        audio_file=audio_file,
        is_read_by_customer=not sender.is_staff,
        is_read_by_staff=sender.is_staff,
    )

    notification_body = body[:120] if body else 'Voice message'

    if sender.is_staff:
        notify_user(
            conversation.customer_id,
            'New staff message',
            notification_body,
            conversation.get_customer_url(),
            'info',
        )
    else:
        notify_staff(
            'New customer message',
            f"{sender.email}: {notification_body}",
            conversation.get_staff_url(),
            'info',
        )

    return message


def serialize_chat_message(message):
    return {
        'id': message.id,
        'body': message.body,
        'audio_url': message.audio_file.url if message.audio_file else None,
        'sender': message.sender.get_full_name() or message.sender.email,
        'sender_id': message.sender_id,
        'is_staff': message.sender.is_staff,
        'created_at': message.created_at.strftime('%b %d, %Y %H:%M'),
    }
