import uuid

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .forms import PaymentFilterForm, PaymentForm
from .models import Invoice, Payment


@login_required
@require_http_methods(['GET'])
def payment_list_view(request):
    payments = Payment.objects.filter(
        student=request.user,
    ).select_related('course').order_by('-created_at')

    form = PaymentFilterForm(request.GET or None)
    if form.is_valid():
        course = form.cleaned_data.get('course')
        status = form.cleaned_data.get('status')
        date_from = form.cleaned_data.get('date_from')
        date_to = form.cleaned_data.get('date_to')

        if course:
            payments = payments.filter(course=course)
        if status:
            payments = payments.filter(status=status)
        if date_from:
            payments = payments.filter(created_at__gte=date_from)
        if date_to:
            payments = payments.filter(created_at__lte=date_to)

    return render(request, 'payments/payment_list.html', {
        'payments': payments,
        'form': form,
    })


@login_required
@require_http_methods(['GET'])
def payment_detail_view(request, transaction_id):
    payment = get_object_or_404(
        Payment.objects.select_related('student', 'course'),
        transaction_id=transaction_id, student=request.user,
    )
    return render(request, 'payments/payment_detail.html', {
        'payment': payment,
    })


@login_required
@require_http_methods(['GET', 'POST'])
def make_payment_view(request):
    if request.method == 'POST':
        form = PaymentForm(data=request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.student = request.user
            payment.transaction_id = str(uuid.uuid4())
            payment.status = Payment.Status.COMPLETED
            payment.paid_at = timezone.now()
            payment.save()

            invoice_number = f'INV-{payment.pk:06d}-{timezone.now().strftime("%Y%m")}'
            Invoice.objects.create(
                payment=payment,
                invoice_number=invoice_number,
                issued_date=timezone.now().date(),
                due_date=timezone.now().date(),
                paid_date=timezone.now().date(),
            )

            messages.success(
                request,
                f'Payment of ${payment.amount} completed successfully.',
            )
            return redirect('payments:detail', transaction_id=payment.transaction_id)
    else:
        form = PaymentForm()

    return render(request, 'payments/make_payment.html', {
        'form': form,
    })


@login_required
@require_http_methods(['GET'])
def invoice_download_view(request, transaction_id):
    payment = get_object_or_404(
        Payment, transaction_id=transaction_id, student=request.user,
    )
    invoice = getattr(payment, 'invoice', None)
    if invoice and invoice.pdf_file and invoice.pdf_file.storage.exists(invoice.pdf_file.name):
        return FileResponse(
            invoice.pdf_file.open('rb'),
            as_attachment=True,
            filename=f'invoice_{invoice.invoice_number}.pdf',
        )
    raise Http404('Invoice PDF not available.')


@login_required
@require_http_methods(['GET'])
def payment_history_view(request):
    payments = Payment.objects.filter(
        student=request.user,
    ).select_related('course').order_by('-created_at')

    total_spent = sum(p.amount for p in payments if p.status == Payment.Status.COMPLETED)

    return render(request, 'payments/payment_history.html', {
        'payments': payments,
        'total_spent': total_spent,
    })
