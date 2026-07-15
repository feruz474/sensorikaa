import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone

from courses.models import Course


class Payment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        COMPLETED = 'completed', 'Completed'
        FAILED = 'failed', 'Failed'
        REFUNDED = 'refunded', 'Refunded'

    class Method(models.TextChoices):
        CARD = 'card', 'Card'
        PAYPAL = 'paypal', 'PayPal'
        CRYPTO = 'crypto', 'Cryptocurrency'
        WALLET = 'wallet', 'Wallet'

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='payments', verbose_name='Student',
    )
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE,
        related_name='payments', verbose_name='Course',
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Amount')
    currency = models.CharField(max_length=3, default='USD', verbose_name='Currency')
    payment_method = models.CharField(
        max_length=10, choices=Method.choices,
        default=Method.CARD, verbose_name='Payment Method',
    )
    transaction_id = models.CharField(
        max_length=100, unique=True, default=uuid.uuid4, editable=False,
        verbose_name='Transaction ID',
    )
    status = models.CharField(
        max_length=10, choices=Status.choices,
        default=Status.PENDING, verbose_name='Status',
    )
    created_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')
    paid_at = models.DateTimeField(blank=True, null=True, verbose_name='Paid At')

    class Meta:
        db_table = 'payments_payment'
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.student.username} - {self.course.title} - {self.amount} {self.currency}'

    def mark_completed(self):
        self.status = self.Status.COMPLETED
        self.paid_at = timezone.now()
        self.save(update_fields=['status', 'paid_at', 'updated_at'])


def invoice_pdf_upload_path(instance, filename):
    return f'payments/invoices/{instance.payment.student_id}/{filename}'


class Invoice(models.Model):
    payment = models.OneToOneField(
        Payment, on_delete=models.CASCADE,
        related_name='invoice', verbose_name='Payment',
    )
    invoice_number = models.CharField(max_length=50, unique=True, verbose_name='Invoice Number')
    issued_date = models.DateField(default=timezone.now, verbose_name='Issued Date')
    due_date = models.DateField(verbose_name='Due Date')
    paid_date = models.DateField(blank=True, null=True, verbose_name='Paid Date')
    pdf_file = models.FileField(
        upload_to=invoice_pdf_upload_path, blank=True, null=True,
        verbose_name='PDF File',
    )

    class Meta:
        db_table = 'payments_invoice'
        verbose_name = 'Invoice'
        verbose_name_plural = 'Invoices'
        ordering = ['-issued_date']

    def __str__(self):
        return f'Invoice {self.invoice_number} - {self.payment.student.username}'
