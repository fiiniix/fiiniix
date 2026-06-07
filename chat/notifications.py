from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


def _send_notification(group_name, title, message, url='', level='info'):
    channel_layer = get_channel_layer()
    if not channel_layer:
        return

    async_to_sync(channel_layer.group_send)(
        group_name,
        {
            'type': 'notification.message',
            'title': title,
            'message': message,
            'url': url,
            'level': level,
        },
    )


def notify_staff(title, message, url='', level='info'):
    _send_notification('staff_notifications', title, message, url, level)


def notify_user(user_id, title, message, url='', level='info'):
    if user_id:
        _send_notification(f'user_{user_id}_notifications', title, message, url, level)
