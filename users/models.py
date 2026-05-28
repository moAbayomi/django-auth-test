from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

# Create your models here.

class User(AbstractUser):
    class Status(models.TextChoices):
        PENDING_REVIEW = ('PENDING_REVIEW', 'Pending Review')
        ACTIVE = ('ACTIVE', 'Active')
        INACTIVE = ('INACTIVE', 'Inactive')

    class Role(models.TextChoices):
        TEACHER = ('TEACHER', 'Teacher')
        ADMIN = ('ADMIN', 'Admin')
        BURSAR = ('BURSAR', 'Bursar')

    middle_name = models.CharField(max_length=50, blank=True)
    age = models.IntegerField(blank=True, null=True)
    email = models.EmailField(unique=True)
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.PENDING_REVIEW)
    role = models.CharField(max_length=50, choices=Role.choices, default=Role.TEACHER)
    onboarding_token = models.UUIDField(null=True, blank=True, unique=True)
    onboarding_token_expires_at = models.DateTimeField(null=True, blank=True)

    s_onboarded = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    groups = models.ManyToManyField('auth.Group', blank=True, help_text='the groups this user belongs to', verbose_name='groups', related_name='custom_user_set')
    user_permissions = models.ManyToManyField('auth.Permission', blank=True, help_text='permissions for this user', verbose_name='user permissions', related_name='custom_user_permissions_set')
    

    def __str__(self):
        return f'{self.get_full_name()} -> {self.email}'



