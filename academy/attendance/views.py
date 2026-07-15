from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from courses.models import Course, Enrollment
from lessons.models import Lesson

from .forms import AttendanceFilterForm, AttendanceForm
from .models import AttendanceRecord


@login_required
@require_http_methods(['GET'])
def attendance_list_view(request):
    user = request.user
    if user.is_teacher or user.is_admin_role:
        records = AttendanceRecord.objects.select_related(
            'student', 'course', 'lesson', 'marked_by',
        )
    else:
        records = AttendanceRecord.objects.filter(student=user).select_related(
            'course', 'lesson', 'marked_by',
        )

    form = AttendanceFilterForm(request.GET or None)
    if form.is_valid():
        course = form.cleaned_data.get('course')
        lesson = form.cleaned_data.get('lesson')
        date_from = form.cleaned_data.get('date_from')
        date_to = form.cleaned_data.get('date_to')
        status = form.cleaned_data.get('status')

        if course:
            records = records.filter(course=course)
        if lesson:
            records = records.filter(lesson=lesson)
        if date_from:
            records = records.filter(date__gte=date_from)
        if date_to:
            records = records.filter(date__lte=date_to)
        if status:
            records = records.filter(status=status)

    return render(request, 'attendance/attendance_list.html', {
        'records': records,
        'form': form,
    })


@login_required
@require_http_methods(['POST'])
def mark_attendance_view(request):
    if not (request.user.is_teacher or request.user.is_admin_role):
        messages.error(request, 'Only teachers can mark attendance.')
        return redirect('attendance:list')

    form = AttendanceForm(data=request.POST)
    if form.is_valid():
        record = form.save(commit=False)
        record.marked_by = request.user
        record.save()
        messages.success(request, 'Attendance marked successfully.')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(request, f'{field}: {error}')

    return redirect(request.POST.get('next', 'attendance:list'))


@login_required
@require_http_methods(['GET'])
def my_attendance_view(request):
    records = AttendanceRecord.objects.filter(
        student=request.user,
    ).select_related('course', 'lesson', 'marked_by').order_by('-date', '-created_at')

    summary = records.values('status').annotate(count=Count('id'))

    return render(request, 'attendance/my_attendance.html', {
        'records': records,
        'summary': summary,
    })


@login_required
@require_http_methods(['GET'])
def attendance_report_view(request):
    if not (request.user.is_teacher or request.user.is_admin_role):
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    user = request.user
    courses = Course.objects.filter(teacher=user) if user.is_teacher else Course.objects.all()

    course_id = request.GET.get('course')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')

    base_qs = AttendanceRecord.objects.all()
    if course_id:
        base_qs = base_qs.filter(course_id=course_id)
    if date_from:
        base_qs = base_qs.filter(date__gte=date_from)
    if date_to:
        base_qs = base_qs.filter(date__lte=date_to)

    per_student = base_qs.values(
        'student__id', 'student__username', 'student__first_name', 'student__last_name',
    ).annotate(
        total=Count('id'),
        present=Count('id', filter=Q(status=AttendanceRecord.Status.PRESENT)),
        absent=Count('id', filter=Q(status=AttendanceRecord.Status.ABSENT)),
        late=Count('id', filter=Q(status=AttendanceRecord.Status.LATE)),
        excused=Count('id', filter=Q(status=AttendanceRecord.Status.EXCUSED)),
    ).order_by('student__last_name', 'student__first_name')

    return render(request, 'attendance/attendance_report.html', {
        'courses': courses,
        'per_student': per_student,
        'selected_course': int(course_id) if course_id else None,
        'date_from': date_from or '',
        'date_to': date_to or '',
    })
