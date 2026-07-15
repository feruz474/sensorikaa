from django.conf import settings
from django.db import models
from django.utils import timezone

from courses.models import Course
from lessons.models import Lesson


class AttendanceRecord(models.Model):
    class Status(models.TextChoices):
        PRESENT = 'present', 'Present'
        ABSENT = 'absent', 'Absent'
        LATE = 'late', 'Late'
        EXCUSED = 'excused', 'Excused'

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='attendance_records', verbose_name='Student',
    )
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE,
        related_name='attendance_records', verbose_name='Course',
    )
    lesson = models.ForeignKey(
        Lesson, on_delete=models.CASCADE,
        related_name='attendance_records', blank=True, null=True,
        verbose_name='Lesson',
    )
    date = models.DateField(verbose_name='Date')
    status = models.CharField(
        max_length=10, choices=Status.choices,
        default=Status.PRESENT, verbose_name='Status',
    )
    marked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='marked_attendance', verbose_name='Marked By',
    )
    notes = models.TextField(blank=True, default='', verbose_name='Notes')
    created_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    class Meta:
        db_table = 'attendance_record'
        verbose_name = 'Attendance Record'
        verbose_name_plural = 'Attendance Records'
        unique_together = ('student', 'lesson', 'date')
        ordering = ['-date', '-created_at']

    def __str__(self):
        lesson_part = f' - {self.lesson.title}' if self.lesson else ''
        return f'{self.student.username} | {self.course.title}{lesson_part} | {self.date} | {self.get_status_display()}'
