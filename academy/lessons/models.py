from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.text import slugify

from courses.models import CourseModule


class Lesson(models.Model):
    module = models.ForeignKey(
        CourseModule, on_delete=models.CASCADE, related_name='lessons', verbose_name='Module',
    )
    title = models.CharField(max_length=200, verbose_name='Title')
    slug = models.SlugField(max_length=250, verbose_name='Slug')
    content = models.TextField(blank=True, default='', verbose_name='Content')
    video_url = models.URLField(blank=True, default='', verbose_name='Video URL')
    duration_minutes = models.PositiveIntegerField(default=0, verbose_name='Duration (minutes)')
    order = models.PositiveIntegerField(default=0, verbose_name='Order')
    is_free = models.BooleanField(default=False, verbose_name='Is Free')
    is_published = models.BooleanField(default=False, verbose_name='Is Published')
    created_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    class Meta:
        db_table = 'lessons_lesson'
        verbose_name = 'Lesson'
        verbose_name_plural = 'Lessons'
        ordering = ['order', 'created_at']

    def __str__(self):
        return f'{self.module.title} - {self.title}'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)


class LessonResource(models.Model):
    lesson = models.ForeignKey(
        Lesson, on_delete=models.CASCADE, related_name='resources', verbose_name='Lesson',
    )
    title = models.CharField(max_length=200, verbose_name='Title')
    file = models.FileField(upload_to='lessons/resources/', verbose_name='File')
    file_type = models.CharField(max_length=50, blank=True, default='', verbose_name='File Type')
    created_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Created At')

    class Meta:
        db_table = 'lessons_resource'
        verbose_name = 'Resource'
        verbose_name_plural = 'Resources'
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class LessonProgress(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='lesson_progress', verbose_name='Student',
    )
    lesson = models.ForeignKey(
        Lesson, on_delete=models.CASCADE, related_name='progress_records', verbose_name='Lesson',
    )
    is_completed = models.BooleanField(default=False, verbose_name='Is Completed')
    completed_at = models.DateTimeField(blank=True, null=True, verbose_name='Completed At')
    time_spent_minutes = models.PositiveIntegerField(default=0, verbose_name='Time Spent (minutes)')

    class Meta:
        db_table = 'lessons_progress'
        verbose_name = 'Lesson Progress'
        verbose_name_plural = 'Lesson Progresses'
        unique_together = ('student', 'lesson')
        ordering = ['-completed_at']

    def __str__(self):
        status = '✓' if self.is_completed else '○'
        return f'{status} {self.student.username} -> {self.lesson.title}'
