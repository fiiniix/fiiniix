from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.urls import reverse
from phonenumber_field.modelfields import PhoneNumberField
from django_countries.fields import CountryField

class UserAccountManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Users must have an email address')

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)

        user.set_password(password)
        user.save()

        return user

    def create_superuser(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Users must have an email address')

        email = self.normalize_email(email)
        user = self.model(email=email, is_superuser= True, is_staff= True, is_active=True, **extra_fields)

        user.set_password(password)
        user.save()

        return user

class User(AbstractBaseUser, PermissionsMixin):
    LEVEL_ONE = 1
    LEVEL_TWO = 2
    LEVEL_THREE = 3
    LEVEL_FOUR = 4
    TYPE_CHOICES = ((LEVEL_ONE, 'L1'),(LEVEL_TWO, 'L2'),(LEVEL_THREE, 'L3'),(LEVEL_FOUR, 'L4'),)
    customer_level_choices = models.PositiveSmallIntegerField(choices=TYPE_CHOICES, blank=True, null=True)
    customer_type = models.CharField(max_length=255)
    username = models.CharField(max_length=255)
    email = models.EmailField(max_length=255, unique=True)
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    middle_name = models.CharField(max_length=150, blank=True)
    country = CountryField()
    phone_number = PhoneNumberField(blank=True)
    postcode = models.CharField(max_length=12, blank=True)
    address_line_1 = models.CharField(max_length=150, blank=True)
    town_city = models.CharField(max_length=150, blank=True, null=True)
    date_of_birth = models.DateField(null=True)
    profile_pic = models.ImageField(upload_to='media/profile/userprofile/', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    email_verified = models.BooleanField(default=False)
    phone_verified = models.BooleanField(default=False)
    otp = models.CharField(max_length=6, blank=True, null=True)

    objects = UserAccountManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    def get_short_name(self):
        return self.first_name

    def __str__(self):
        return self.email

    def get_absolute_url(self):
        return reverse('authentication:profileview', args=[self.username])



class Notification(models.Model):
    is_read = models.BooleanField(default=False)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    def get_absolute_url(self):
        return reverse('authentications:notify-detail', args=[self.user])

    def __str__(self):
        return self.message


class State(models.Model):
    stateName = models.CharField(max_length=225)

    def __str__(self):
        return self.stateName


class LGA(models.Model):
    state = models.ForeignKey(State, related_name='local_gov', on_delete=models.CASCADE)
    localGovName = models.CharField(max_length=225)

    def __str__(self):
        return self.localGovName



