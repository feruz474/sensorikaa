import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import CertificateGenerationForm
from .models import Certificate


@login_required
@require_http_methods(['GET'])
def certificate_list_view(request):
    certificates = Certificate.objects.filter(
        student=request.user,
    ).select_related('course', 'template').order_by('-issued_date')

    return render(request, 'certificates/certificate_list.html', {
        'certificates': certificates,
    })


@require_http_methods(['GET'])
def certificate_detail_view(request, certificate_id):
    cert = get_object_or_404(
        Certificate.objects.select_related('student', 'course', 'template'),
        certificate_id=certificate_id,
    )
    return render(request, 'certificates/certificate_detail.html', {
        'certificate': cert,
    })


@require_http_methods(['GET'])
def verify_certificate_view(request, certificate_id):
    try:
        cert = Certificate.objects.select_related('student', 'course').get(
            certificate_id=certificate_id, is_verified=True,
        )
        is_valid = True
    except Certificate.DoesNotExist:
        cert = None
        is_valid = False

    return render(request, 'certificates/verify_certificate.html', {
        'certificate': cert,
        'is_valid': is_valid,
    })


@login_required
@require_http_methods(['GET'])
def download_certificate_view(request, certificate_id):
    cert = get_object_or_404(
        Certificate, certificate_id=certificate_id, student=request.user,
    )
    if cert.pdf_file and cert.pdf_file.storage.exists(cert.pdf_file.name):
        return FileResponse(
            cert.pdf_file.open('rb'),
            as_attachment=True,
            filename=f'certificate_{cert.certificate_id}.pdf',
        )
    raise Http404('PDF file not available.')


@login_required
@require_http_methods(['GET', 'POST'])
def generate_certificate_view(request):
    if not (request.user.is_teacher or request.user.is_admin_role):
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    if request.method == 'POST':
        form = CertificateGenerationForm(data=request.POST)
        if form.is_valid():
            cert = form.save(commit=False)
            if isinstance(cert.metadata, str):
                try:
                    cert.metadata = json.loads(cert.metadata)
                except (json.JSONDecodeError, TypeError):
                    cert.metadata = {}
            cert.save()
            messages.success(
                request,
                f'Certificate issued to {cert.student.get_full_name() or cert.student.username}.',
            )
            return redirect('certificates:detail', certificate_id=cert.certificate_id)
    else:
        form = CertificateGenerationForm()

    return render(request, 'certificates/generate_certificate.html', {
        'form': form,
    })
