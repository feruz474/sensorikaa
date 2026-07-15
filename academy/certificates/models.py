import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone

from courses.models import Course


def template_upload_path(instance, filename):
    return f'certificates/templates/{instance.name}/{filename}'


def certificate_pdf_upload_path(instance, filename):
    return f'certificates/pdfs/{instance.student_id}/{filename}'


class CertificateTemplate(models.Model):
    name = models.CharField(max_length=200, unique=True, verbose_name='Name')
    template_image = models.ImageField(
        upload_to=template_upload_path, blank=True, null=True,
        verbose_name='Template Image',
    )
    layout_data = models.JSONField(default=dict, blank=True, verbose_name='Layout Data')
    is_active = models.BooleanField(default=True, verbose_name='Is Active')
    created_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Created At')

    class Meta:
        db_table = 'certificates_template'
        verbose_name = 'Certificate Template'
        verbose_name_plural = 'Certificate Templates'
        ordering = ['name']

    def __str__(self):
        return self.name


class Certificate(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='certificates', verbose_name='Student',
    )
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE,
        related_name='certificates', verbose_name='Course',
    )
    certificate_id = models.UUIDField(
        default=uuid.uuid4, unique=True, editable=False,
        verbose_name='Certificate ID',
    )
    issued_date = models.DateField(default=timezone.now, verbose_name='Issued Date')
    template = models.ForeignKey(
        CertificateTemplate, on_delete=models.SET_NULL,
        blank=True, null=True, related_name='certificates',
        verbose_name='Template',
    )
    is_verified = models.BooleanField(default=True, verbose_name='Is Verified')
    pdf_file = models.FileField(
        upload_to=certificate_pdf_upload_path, blank=True, null=True,
        verbose_name='PDF File',
    )
    metadata = models.JSONField(default=dict, blank=True, verbose_name='Metadata')

    class Meta:
        db_table = 'certificates_certificate'
        verbose_name = 'Certificate'
        verbose_name_plural = 'Certificates'
        unique_together = ('student', 'course')
        ordering = ['-issued_date']

    def __str__(self):
        return f'{self.student.username} - {self.course.title}'
