import os
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


def avatar_upload_path(instance, filename):
    ext = filename.split('.')[-1] if '.' in filename else 'jpg'
    name = f"avatar_{instance.pk or 'new'}.{ext}"
    return os.path.join('avatars', name)


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = 'student', 'Student'
        TEACHER = 'teacher', 'Teacher'
        ADMIN = 'admin', 'Admin'

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.STUDENT,
        verbose_name='Role',
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        default='',
        verbose_name='Phone Number',
    )
    avatar = models.ImageField(
        upload_to=avatar_upload_path,
        blank=True,
        null=True,
        verbose_name='Avatar',
    )
    bio = models.TextField(
        max_length=500,
        blank=True,
        default='',
        verbose_name='Biography',
    )
    date_of_birth = models.DateField(
        blank=True,
        null=True,
        verbose_name='Date of Birth',
    )
    created_at = models.DateTimeField(
        default=timezone.now,
        editable=False,
        verbose_name='Created At',
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Updated At',
    )

    class Meta:
        db_table = 'accounts_user'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']

    def __str__(self):
        return self.get_full_name() or self.username

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT

    @property
    def is_teacher(self):
        return self.role == self.Role.TEACHER

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN
