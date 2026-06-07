from django.apps import AppConfig


class MainpageConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'mainpage'

    def ready(self):
        # Fix index_together issue for django-notifications-hq under Django 5.x
        try:
            from notifications.models import Notification
            if hasattr(Notification._meta, 'original_attrs') and 'index_together' in Notification._meta.original_attrs:
                current = Notification._meta.original_attrs['index_together']
                if current and isinstance(current, tuple) and all(isinstance(x, str) for x in current):
                    Notification._meta.original_attrs['index_together'] = (current,)
            if hasattr(Notification._meta, 'index_together') and Notification._meta.index_together:
                current = Notification._meta.index_together
                if current and isinstance(current, tuple) and all(isinstance(x, str) for x in current):
                    Notification._meta.index_together = (current,)
        except Exception:
            pass
