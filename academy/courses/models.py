from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='Name')
    slug = models.SlugField(max_length=120, unique=True, verbose_name='Slug')
    description = models.TextField(blank=True, default='', verbose_name='Description')
    icon = models.CharField(max_length=50, blank=True, default='', verbose_name='Icon')
    created_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Created At')

    class Meta:
        db_table = 'courses_category'
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Course(models.Model):
    class Difficulty(models.TextChoices):
        BEGINNER = 'beginner', 'Beginner'
        INTERMEDIATE = 'intermediate', 'Intermediate'
        ADVANCED = 'advanced', 'Advanced'

    title = models.CharField(max_length=200, verbose_name='Title')
    slug = models.SlugField(max_length=250, unique=True, verbose_name='Slug')
    description = models.TextField(verbose_name='Description')
    short_description = models.CharField(max_length=300, blank=True, default='', verbose_name='Short Description')
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name='courses', verbose_name='Category',
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='taught_courses',
        limit_choices_to={'role': 'teacher'}, verbose_name='Teacher',
    )
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Price')
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name='Discount Price')
    duration_weeks = models.PositiveIntegerField(default=1, verbose_name='Duration (weeks)')
    difficulty = models.CharField(max_length=12, choices=Difficulty.choices, default=Difficulty.BEGINNER, verbose_name='Difficulty')
    thumbnail = models.ImageField(upload_to='courses/thumbnails/', blank=True, null=True, verbose_name='Thumbnail')
    curriculum = models.TextField(blank=True, default='', verbose_name='Curriculum')
    requirements = models.TextField(blank=True, default='', verbose_name='Requirements')
    is_published = models.BooleanField(default=False, verbose_name='Is Published')
    is_featured = models.BooleanField(default=False, verbose_name='Is Featured')
    students_count = models.PositiveIntegerField(default=0, verbose_name='Students Count')
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0, verbose_name='Rating')
    created_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    class Meta:
        db_table = 'courses_course'
        verbose_name = 'Course'
        verbose_name_plural = 'Courses'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)


class CourseModule(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules', verbose_name='Course')
    title = models.CharField(max_length=200, verbose_name='Title')
    description = models.TextField(blank=True, default='', verbose_name='Description')
    order = models.PositiveIntegerField(default=0, verbose_name='Order')
    created_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Created At')

    class Meta:
        db_table = 'courses_module'
        verbose_name = 'Module'
        verbose_name_plural = 'Modules'
        ordering = ['order', 'created_at']

    def __str__(self):
        return f'{self.course.title} - {self.title}'


class Enrollment(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='enrollments', verbose_name='Student',
    )
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments', verbose_name='Course')
    enrolled_at = models.DateTimeField(default=timezone.now, verbose_name='Enrolled At')
    is_completed = models.BooleanField(default=False, verbose_name='Is Completed')
    completed_at = models.DateTimeField(blank=True, null=True, verbose_name='Completed At')
    progress_percent = models.PositiveSmallIntegerField(default=0, verbose_name='Progress Percent')

    class Meta:
        db_table = 'courses_enrollment'
        verbose_name = 'Enrollment'
        verbose_name_plural = 'Enrollments'
        unique_together = ('student', 'course')
        ordering = ['-enrolled_at']

    def __str__(self):
        return f'{self.student.username} -> {self.course.title}'
