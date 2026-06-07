from django.db.models.signals import post_save, post_delete
from .models import User, Staff
from django.dispatch import receiver
from iotPowerSystem.models import UserProfile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance, first_name=instance.first_name)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.userprofile.save()


@receiver(post_save, sender=Staff)
def sync_staff_to_user(sender, instance, created, **kwargs):
    """
    Synchronizes the Staff account into the AUTH_USER_MODEL (User) so they can log in.
    """
    user, user_created = User.objects.get_or_create(
        email=instance.email,
        defaults={
            'username': instance.username,
            'first_name': instance.first_name,
            'last_name': instance.last_name,
            'is_staff': True,
            'is_active': instance.is_active,
            'is_superuser': instance.is_superuser,
            'password': instance.password,
        }
    )
    
    if not user_created:
        # Update existing User record to match the Staff details
        user.username = instance.username
        user.first_name = instance.first_name
        user.last_name = instance.last_name
        user.is_staff = True
        user.is_active = instance.is_active
        user.is_superuser = instance.is_superuser
        user.password = instance.password
        user.save()


@receiver(post_delete, sender=Staff)
def revoke_staff_privileges(sender, instance, **kwargs):
    """
    Revokes staff status on the corresponding User record when a Staff record is deleted.
    """
    try:
        user = User.objects.get(email=instance.email)
        user.is_staff = False
        user.save()
    except User.DoesNotExist:
        pass