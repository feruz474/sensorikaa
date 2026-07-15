from django.conf import settings
from django.db import models
from django.utils import timezone


class Notification(models.Model):
    class Type(models.TextChoices):
        INFO = 'info', 'Info'
        SUCCESS = 'success', 'Success'
        WARNING = 'warning', 'Warning'
        ERROR = 'error', 'Error'
        MESSAGE = 'message', 'Message'

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='notifications', verbose_name='Recipient',
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        blank=True, null=True, related_name='acted_notifications',
        verbose_name='Actor',
    )
    notification_type = models.CharField(
        max_length=10, choices=Type.choices,
        default=Type.INFO, verbose_name='Type',
    )
    title = models.CharField(max_length=200, verbose_name='Title')
    message = models.TextField(verbose_name='Message')
    link = models.URLField(blank=True, default='', verbose_name='Link')
    is_read = models.BooleanField(default=False, verbose_name='Is Read')
    created_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Created At')

    class Meta:
        db_table = 'notifications_notification'
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        ordering = ['-created_at']

    def __str__(self):
        return f'[{self.get_notification_type_display()}] {self.title}'

    def mark_as_read(self):
        self.is_read = True
        self.save(update_fields=['is_read'])
