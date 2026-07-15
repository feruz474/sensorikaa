from django.conf import settings
from django.db import models
from django.utils import timezone

from lessons.models import Lesson


def homework_file_upload_path(instance, filename):
    return f'homework/submissions/student_{instance.student_id}/lesson_{instance.homework.lesson_id}/{filename}'


class Homework(models.Model):
    lesson = models.ForeignKey(
        Lesson, on_delete=models.CASCADE, related_name='homeworks', verbose_name='Lesson',
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='created_homeworks',
        limit_choices_to={'role': 'teacher'}, verbose_name='Teacher',
    )
    title = models.CharField(max_length=200, verbose_name='Title')
    description = models.TextField(blank=True, default='', verbose_name='Description')
    due_date = models.DateTimeField(blank=True, null=True, verbose_name='Due Date')
    max_score = models.PositiveIntegerField(default=100, verbose_name='Max Score')
    is_published = models.BooleanField(default=False, verbose_name='Is Published')
    created_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    class Meta:
        db_table = 'homework_homework'
        verbose_name = 'Homework'
        verbose_name_plural = 'Homeworks'
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class HomeworkSubmission(models.Model):
    homework = models.ForeignKey(
        Homework, on_delete=models.CASCADE, related_name='submissions', verbose_name='Homework',
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='homework_submissions', verbose_name='Student',
    )
    file = models.FileField(
        upload_to=homework_file_upload_path, blank=True, null=True, verbose_name='File',
    )
    content = models.TextField(blank=True, default='', verbose_name='Content')
    submitted_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Submitted At')
    score = models.PositiveIntegerField(blank=True, null=True, verbose_name='Score')
    feedback = models.TextField(blank=True, default='', verbose_name='Feedback')
    is_graded = models.BooleanField(default=False, verbose_name='Is Graded')
    graded_at = models.DateTimeField(blank=True, null=True, verbose_name='Graded At')
    grader = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True,
        related_name='graded_submissions', verbose_name='Grader',
    )

    class Meta:
        db_table = 'homework_submission'
        verbose_name = 'Homework Submission'
        verbose_name_plural = 'Homework Submissions'
        unique_together = ('homework', 'student')
        ordering = ['-submitted_at']

    def __str__(self):
        return f'{self.student.username} - {self.homework.title}'
