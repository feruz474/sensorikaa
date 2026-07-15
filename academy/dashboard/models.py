from django.conf import settings
from django.db import models
from django.utils import timezone


class WebsiteSetting(models.Model):
    key = models.CharField(max_length=100, unique=True, verbose_name='Key')
    value = models.TextField(verbose_name='Value')
    description = models.CharField(max_length=300, blank=True, default='', verbose_name='Description')

    class Meta:
        db_table = 'dashboard_website_setting'
        verbose_name = 'Website Setting'
        verbose_name_plural = 'Website Settings'

    def __str__(self):
        return self.key


class FAQ(models.Model):
    question = models.CharField(max_length=300, verbose_name='Question')
    answer = models.TextField(verbose_name='Answer')
    order = models.PositiveIntegerField(default=0, verbose_name='Order')
    is_published = models.BooleanField(default=True, verbose_name='Is Published')
    created_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Created At')

    class Meta:
        db_table = 'dashboard_faq'
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQs'
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.question


class Testimonial(models.Model):
    student_name = models.CharField(max_length=200, verbose_name='Student Name')
    student_role = models.CharField(max_length=200, blank=True, default='', verbose_name='Student Role')
    content = models.TextField(verbose_name='Content')
    rating = models.PositiveSmallIntegerField(default=5, verbose_name='Rating')
    avatar = models.ImageField(upload_to='testimonials/', blank=True, null=True, verbose_name='Avatar')
    is_published = models.BooleanField(default=True, verbose_name='Is Published')
    created_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Created At')

    class Meta:
        db_table = 'dashboard_testimonial'
        verbose_name = 'Testimonial'
        verbose_name_plural = 'Testimonials'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.student_name} - {self.rating}/5'


class MediaFile(models.Model):
    file = models.FileField(upload_to='media_library/', verbose_name='File')
    title = models.CharField(max_length=200, verbose_name='Title')
    description = models.TextField(blank=True, default='', verbose_name='Description')
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        blank=True, null=True, related_name='uploaded_media', verbose_name='Uploaded By',
    )
    uploaded_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Uploaded At')

    class Meta:
        db_table = 'dashboard_media_file'
        verbose_name = 'Media File'
        verbose_name_plural = 'Media Files'
        ordering = ['-uploaded_at']

    def __str__(self):
        return self.title


class Message(models.Model):
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='sent_messages', verbose_name='Sender',
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='received_messages', verbose_name='Recipient',
    )
    subject = models.CharField(max_length=200, verbose_name='Subject')
    body = models.TextField(verbose_name='Body')
    is_read = models.BooleanField(default=False, verbose_name='Is Read')
    sent_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Sent At')
    read_at = models.DateTimeField(blank=True, null=True, verbose_name='Read At')

    class Meta:
        db_table = 'dashboard_message'
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'
        ordering = ['-sent_at']

    def __str__(self):
        return f'{self.sender.username} -> {self.recipient.username}: {self.subject}'

    def mark_as_read(self):
        self.is_read = True
        self.read_at = timezone.now()
        self.save(update_fields=['is_read', 'read_at'])
