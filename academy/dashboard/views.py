from collections import defaultdict
from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from accounts.models import User
from attendance.models import AttendanceRecord
from certificates.models import Certificate
from courses.models import Course, Enrollment
from homework.models import Homework, HomeworkSubmission
from lessons.models import Lesson, LessonProgress
from notifications.models import Notification
from payments.models import Payment
from tests_app.models import Quiz, QuizAttempt

from .models import FAQ, MediaFile, Message, Testimonial, WebsiteSetting


def _admin_stats():
    total_students = User.objects.filter(role='student').count()
    total_teachers = User.objects.filter(role='teacher').count()
    total_courses = Course.objects.count()
    total_published_courses = Course.objects.filter(is_published=True).count()
    total_enrollments = Enrollment.objects.count()
    total_payments = Payment.objects.count()
    total_revenue = Payment.objects.filter(
        status='completed',
    ).aggregate(t=Sum('amount'))['t'] or 0
    total_certificates = Certificate.objects.count()
    pending_grading = HomeworkSubmission.objects.filter(is_graded=False).count()
    recent_enrollments = Enrollment.objects.select_related(
        'student', 'course',
    ).order_by('-enrolled_at')[:10]
    recent_payments = Payment.objects.select_related(
        'student', 'course',
    ).order_by('-created_at')[:10]

    return {
        'total_students': total_students,
        'total_teachers': total_teachers,
        'total_courses': total_courses,
        'total_published_courses': total_published_courses,
        'total_enrollments': total_enrollments,
        'total_payments': total_payments,
        'total_revenue': total_revenue,
        'total_certificates': total_certificates,
        'pending_grading': pending_grading,
        'recent_enrollments': recent_enrollments,
        'recent_payments': recent_payments,
    }


def _teacher_courses(teacher):
    return Course.objects.filter(teacher=teacher)


def _teacher_students(teacher):
    return User.objects.filter(
        role='student',
        enrollments__course__teacher=teacher,
    ).distinct()


def _student_enrollments(student):
    return Enrollment.objects.filter(
        student=student,
    ).select_related('course', 'course__category', 'course__teacher')


def _attendance_rate(student, course=None):
    qs = AttendanceRecord.objects.filter(student=student)
    if course:
        qs = qs.filter(course=course)
    total = qs.count()
    if total == 0:
        return 0
    present = qs.filter(status__in=['present', 'late']).count()
    return round(present / total * 100, 1)


# ---------------------------------------------------------------------------
# HOME
# ---------------------------------------------------------------------------


@login_required
def home_view(request):
    user = request.user
    if user.is_admin_role:
        return redirect('dashboard:admin_dashboard')
    if user.is_teacher:
        return redirect('dashboard:teacher_dashboard')
    return redirect('dashboard:student_dashboard')


# ---------------------------------------------------------------------------
# STUDENT VIEWS
# ---------------------------------------------------------------------------


@login_required
def student_dashboard_view(request):
    student = request.user
    enrollments = _student_enrollments(student)
    enrolled_count = enrollments.count()
    cert_count = Certificate.objects.filter(student=student).count()
    att_rate = _attendance_rate(student)

    now = timezone.now()
    upcoming_lessons = Lesson.objects.filter(
        module__course__enrollments__student=student,
        is_published=True,
    ).select_related('module', 'module__course').order_by('created_at')[:5]

    recent_submissions = HomeworkSubmission.objects.filter(
        student=student,
    ).select_related('homework', 'homework__lesson').order_by('-submitted_at')[:5]

    recent_grades = HomeworkSubmission.objects.filter(
        student=student, is_graded=True,
    ).select_related('homework').order_by('-graded_at')[:5]

    notifications = Notification.objects.filter(
        recipient=student, is_read=False,
    ).order_by('-created_at')[:10]

    quiz_attempts = QuizAttempt.objects.filter(
        student=student,
    ).select_related('quiz').order_by('-started_at')[:5]

    return render(request, 'dashboard/student/dashboard.html', {
        'enrollments': enrollments,
        'enrolled_count': enrolled_count,
        'certificates_count': cert_count,
        'attendance_rate': att_rate,
        'upcoming_lessons': upcoming_lessons,
        'recent_submissions': recent_submissions,
        'recent_grades': recent_grades,
        'notifications': notifications,
        'quiz_attempts': quiz_attempts,
    })


@login_required
def student_courses_view(request):
    enrollments = _student_enrollments(request.user)
    return render(request, 'dashboard/student/courses.html', {
        'enrollments': enrollments,
    })


@login_required
def student_lessons_view(request):
    enrollment_id = request.GET.get('enrollment')
    if enrollment_id:
        enrollment = get_object_or_404(
            Enrollment, pk=enrollment_id, student=request.user,
        )
        lessons = Lesson.objects.filter(
            module__course=enrollment.course, is_published=True,
        ).select_related('module').order_by('module__order', 'order')
    else:
        enrollment = None
        lessons = []
    enrollments = _student_enrollments(request.user)
    return render(request, 'dashboard/student/lessons.html', {
        'enrollments': enrollments,
        'selected_enrollment': enrollment,
        'lessons': lessons,
    })


@login_required
def student_homework_view(request):
    submissions = HomeworkSubmission.objects.filter(
        student=request.user,
    ).select_related('homework', 'homework__lesson', 'homework__lesson__module__course')
    return render(request, 'dashboard/student/homework.html', {
        'submissions': submissions,
    })


@login_required
def student_tests_view(request):
    attempts = QuizAttempt.objects.filter(
        student=request.user,
    ).select_related('quiz', 'quiz__lesson', 'quiz__lesson__module__course')
    return render(request, 'dashboard/student/tests.html', {
        'attempts': attempts,
    })


@login_required
def student_certificates_view(request):
    certs = Certificate.objects.filter(student=request.user).select_related('course', 'template')
    return render(request, 'dashboard/student/certificates.html', {
        'certificates': certs,
    })


@login_required
def student_attendance_view(request):
    records = AttendanceRecord.objects.filter(
        student=request.user,
    ).select_related('course', 'lesson').order_by('-date', '-created_at')
    attendance_rate = _attendance_rate(request.user)
    return render(request, 'dashboard/student/attendance.html', {
        'records': records,
        'attendance_rate': attendance_rate,
    })


@login_required
def student_payments_view(request):
    payments = Payment.objects.filter(
        student=request.user,
    ).select_related('course').order_by('-created_at')
    return render(request, 'dashboard/student/payments.html', {
        'payments': payments,
    })


@login_required
def student_messages_view(request):
    conversations = Message.objects.filter(
        Q(sender=request.user) | Q(recipient=request.user),
    ).select_related('sender', 'recipient').order_by('-sent_at')[:50]
    return render(request, 'dashboard/student/messages.html', {
        'conversations': conversations,
    })


@login_required
def student_calendar_view(request):
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)

    lessons = Lesson.objects.filter(
        module__course__enrollments__student=request.user,
        is_published=True,
    ).select_related('module', 'module__course')[:20]

    homework_deadlines = Homework.objects.filter(
        lesson__module__course__enrollments__student=request.user,
        is_published=True,
        due_date__isnull=False,
    ).order_by('due_date')[:20]

    return render(request, 'dashboard/student/calendar.html', {
        'today': today,
        'week_start': week_start,
        'week_end': week_end,
        'lessons': lessons,
        'homework_deadlines': homework_deadlines,
    })


@login_required
def student_downloads_view(request):
    media = MediaFile.objects.filter(
        Q(uploaded_by=request.user) | Q(uploaded_by__isnull=False),
    ).select_related('uploaded_by').order_by('-uploaded_at')
    return render(request, 'dashboard/student/downloads.html', {
        'media_files': media,
    })


@login_required
@require_http_methods(['GET', 'POST'])
def student_settings_view(request):
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.phone = request.POST.get('phone', user.phone)
        user.save(update_fields=['first_name', 'last_name', 'email', 'phone'])
        messages.success(request, 'Settings updated successfully.')
        return redirect('dashboard:student_settings')

    return render(request, 'dashboard/student/settings.html', {
        'user': request.user,
    })


@login_required
@require_http_methods(['GET', 'POST'])
def student_profile_view(request):
    user = request.user
    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.phone = request.POST.get('phone', user.phone)
        user.bio = request.POST.get('bio', user.bio)
        if request.FILES.get('avatar'):
            user.avatar = request.FILES['avatar']
        user.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('dashboard:student_profile')

    return render(request, 'dashboard/student/profile.html', {
        'profile_user': user,
    })


# ---------------------------------------------------------------------------
# TEACHER VIEWS
# ---------------------------------------------------------------------------


@login_required
def teacher_dashboard_view(request):
    teacher = request.user
    courses = _teacher_courses(teacher)
    course_ids = courses.values_list('pk', flat=True)
    students = _teacher_students(teacher)
    student_count = students.count()
    course_count = courses.count()

    pending_submissions = HomeworkSubmission.objects.filter(
        homework__lesson__module__course__teacher=teacher,
        is_graded=False,
    ).count()

    upcoming_lessons = Lesson.objects.filter(
        module__course__teacher=teacher,
        is_published=True,
    ).select_related('module', 'module__course').order_by('created_at')[:10]

    recent_submissions = HomeworkSubmission.objects.filter(
        homework__lesson__module__course__teacher=teacher,
    ).select_related('student', 'homework').order_by('-submitted_at')[:10]

    total_quiz_attempts = QuizAttempt.objects.filter(
        quiz__lesson__module__course__teacher=teacher,
    ).count()

    avg_score = HomeworkSubmission.objects.filter(
        homework__lesson__module__course__teacher=teacher,
        is_graded=True,
    ).aggregate(avg=Avg('score'))['avg'] or 0

    attendance_today = AttendanceRecord.objects.filter(
        course__teacher=teacher,
        date=date.today(),
    ).count()

    return render(request, 'dashboard/teacher/dashboard.html', {
        'courses': courses,
        'student_count': student_count,
        'course_count': course_count,
        'pending_submissions': pending_submissions,
        'upcoming_lessons': upcoming_lessons,
        'recent_submissions': recent_submissions,
        'total_quiz_attempts': total_quiz_attempts,
        'avg_score': round(avg_score, 1),
        'attendance_today': attendance_today,
    })


@login_required
def teacher_students_view(request):
    teacher = request.user
    students = _teacher_students(teacher).order_by('last_name', 'first_name')
    return render(request, 'dashboard/teacher/students.html', {
        'students': students,
    })


@login_required
def teacher_courses_view(request):
    courses = _teacher_courses(request.user).select_related('category')
    return render(request, 'dashboard/teacher/courses.html', {
        'courses': courses,
    })


@login_required
def teacher_lessons_view(request):
    course_id = request.GET.get('course')
    if course_id:
        course = get_object_or_404(Course, pk=course_id, teacher=request.user)
        lessons = Lesson.objects.filter(
            module__course=course,
        ).select_related('module').order_by('module__order', 'order')
    else:
        course = None
        lessons = []
    courses = _teacher_courses(request.user)
    return render(request, 'dashboard/teacher/lessons.html', {
        'courses': courses,
        'selected_course': course,
        'lessons': lessons,
    })


@login_required
def teacher_homework_view(request):
    course_id = request.GET.get('course')
    if course_id:
        course = get_object_or_404(Course, pk=course_id, teacher=request.user)
        homeworks = Homework.objects.filter(
            lesson__module__course=course,
        ).select_related('lesson', 'lesson__module').order_by('-created_at')
    else:
        course = None
        homeworks = Homework.objects.filter(
            lesson__module__course__teacher=request.user,
        ).select_related('lesson', 'lesson__module', 'lesson__module__course').order_by('-created_at')
    courses = _teacher_courses(request.user)
    return render(request, 'dashboard/teacher/homework.html', {
        'courses': courses,
        'selected_course': course,
        'homeworks': homeworks,
    })


@login_required
def teacher_tests_view(request):
    course_id = request.GET.get('course')
    if course_id:
        course = get_object_or_404(Course, pk=course_id, teacher=request.user)
        quizzes = Quiz.objects.filter(
            lesson__module__course=course,
        ).select_related('lesson', 'lesson__module').order_by('-created_at')
    else:
        course = None
        quizzes = Quiz.objects.filter(
            lesson__module__course__teacher=request.user,
        ).select_related('lesson', 'lesson__module', 'lesson__module__course').order_by('-created_at')
    courses = _teacher_courses(request.user)
    return render(request, 'dashboard/teacher/tests.html', {
        'courses': courses,
        'selected_course': course,
        'quizzes': quizzes,
    })


@login_required
def teacher_attendance_view(request):
    course_id = request.GET.get('course')
    date_str = request.GET.get('date', str(date.today()))

    if course_id:
        course = get_object_or_404(Course, pk=course_id, teacher=request.user)
        records = AttendanceRecord.objects.filter(
            course=course, date=date_str,
        ).select_related('student', 'lesson').order_by('student__last_name')
        enrolled_students = User.objects.filter(
            role='student', enrollments__course=course,
        ).order_by('last_name', 'first_name')
    else:
        course = None
        records = []
        enrolled_students = []

    courses = _teacher_courses(request.user)
    return render(request, 'dashboard/teacher/attendance.html', {
        'courses': courses,
        'selected_course': course,
        'records': records,
        'enrolled_students': enrolled_students,
        'selected_date': date_str,
    })


@login_required
def teacher_analytics_view(request):
    teacher = request.user
    courses = _teacher_courses(teacher)
    course_ids = courses.values_list('pk', flat=True)

    enrollment_counts = list(
        Enrollment.objects.filter(course__in=course_ids)
        .values('course__title')
        .annotate(total=Count('pk'))
        .order_by('-total')
    )

    avg_scores = list(
        HomeworkSubmission.objects.filter(
            homework__lesson__module__course__teacher=teacher,
            is_graded=True,
        ).values('homework__title').annotate(avg=Avg('score')).order_by('-avg')[:10]
    )

    attendance_stats = list(
        AttendanceRecord.objects.filter(course__teacher=teacher)
        .values('status')
        .annotate(total=Count('pk'))
    )

    total_students = _teacher_students(teacher).count()

    return render(request, 'dashboard/teacher/analytics.html', {
        'courses': courses,
        'enrollment_counts': enrollment_counts,
        'avg_scores': avg_scores,
        'attendance_stats': attendance_stats,
        'total_students': total_students,
    })


@login_required
def teacher_messages_view(request):
    conversations = Message.objects.filter(
        Q(sender=request.user) | Q(recipient=request.user),
    ).select_related('sender', 'recipient').order_by('-sent_at')[:50]
    return render(request, 'dashboard/teacher/messages.html', {
        'conversations': conversations,
    })


# ---------------------------------------------------------------------------
# ADMIN VIEWS
# ---------------------------------------------------------------------------


@login_required
def admin_dashboard_view(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')
    stats = _admin_stats()
    return render(request, 'dashboard/admin/dashboard.html', stats)


@login_required
def admin_students_view(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')
    students = User.objects.filter(role='student').order_by('-date_joined')
    return render(request, 'dashboard/admin/students.html', {
        'students': students,
    })


@login_required
def admin_teachers_view(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')
    teachers = User.objects.filter(role='teacher').order_by('-date_joined')
    return render(request, 'dashboard/admin/teachers.html', {
        'teachers': teachers,
    })


@login_required
def admin_courses_view(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')
    courses = Course.objects.select_related(
        'category', 'teacher',
    ).order_by('-created_at')
    return render(request, 'dashboard/admin/courses.html', {
        'courses': courses,
    })


@login_required
def admin_lessons_view(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')
    lessons = Lesson.objects.select_related(
        'module', 'module__course',
    ).order_by('-created_at')
    return render(request, 'dashboard/admin/lessons.html', {
        'lessons': lessons,
    })


@login_required
def admin_payments_view(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')
    payments = Payment.objects.select_related(
        'student', 'course',
    ).order_by('-created_at')
    total_revenue = Payment.objects.filter(status='completed').aggregate(
        t=Sum('amount'),
    )['t'] or 0
    return render(request, 'dashboard/admin/payments.html', {
        'payments': payments,
        'total_revenue': total_revenue,
    })


@login_required
def admin_certificates_view(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')
    certs = Certificate.objects.select_related(
        'student', 'course', 'template',
    ).order_by('-issued_date')
    return render(request, 'dashboard/admin/certificates.html', {
        'certificates': certs,
    })


@login_required
def admin_analytics_view(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    total_students = User.objects.filter(role='student').count()
    total_teachers = User.objects.filter(role='teacher').count()
    total_courses = Course.objects.count()
    total_enrollments = Enrollment.objects.count()
    total_revenue = Payment.objects.filter(status='completed').aggregate(
        t=Sum('amount'),
    )['t'] or 0

    enrollments_by_course = list(
        Enrollment.objects.values('course__title')
        .annotate(total=Count('pk'))
        .order_by('-total')[:10]
    )

    payments_by_month = list(
        Payment.objects.filter(status='completed')
        .extra(select={'month': "strftime('%%Y-%%m', created_at)"})
        .values('month')
        .annotate(total=Sum('amount'), count=Count('pk'))
        .order_by('month')
    )

    registrations_by_month = list(
        User.objects.filter(role='student')
        .extra(select={'month': "strftime('%%Y-%%m', date_joined)"})
        .values('month')
        .annotate(total=Count('pk'))
        .order_by('month')
    )

    return render(request, 'dashboard/admin/analytics.html', {
        'total_students': total_students,
        'total_teachers': total_teachers,
        'total_courses': total_courses,
        'total_enrollments': total_enrollments,
        'total_revenue': total_revenue,
        'enrollments_by_course': enrollments_by_course,
        'payments_by_month': payments_by_month,
        'registrations_by_month': registrations_by_month,
    })


@login_required
@require_http_methods(['GET', 'POST'])
def admin_settings_view(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    if request.method == 'POST':
        for key in request.POST:
            if key.startswith('setting_'):
                setting_key = key.replace('setting_', '', 1)
                WebsiteSetting.objects.update_or_create(
                    key=setting_key,
                    defaults={'value': request.POST[key]},
                )
        messages.success(request, 'Settings saved successfully.')
        return redirect('dashboard:admin_settings')

    settings = WebsiteSetting.objects.all().order_by('key')
    return render(request, 'dashboard/admin/settings.html', {
        'settings': settings,
    })


@login_required
@require_http_methods(['GET', 'POST'])
def admin_faq_view(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add':
            FAQ.objects.create(
                question=request.POST.get('question'),
                answer=request.POST.get('answer'),
                order=int(request.POST.get('order', 0)),
                is_published=request.POST.get('is_published') == 'on',
            )
            messages.success(request, 'FAQ added successfully.')
        elif action == 'edit':
            faq = get_object_or_404(FAQ, pk=request.POST.get('faq_id'))
            faq.question = request.POST.get('question')
            faq.answer = request.POST.get('answer')
            faq.order = int(request.POST.get('order', 0))
            faq.is_published = request.POST.get('is_published') == 'on'
            faq.save()
            messages.success(request, 'FAQ updated successfully.')
        elif action == 'delete':
            FAQ.objects.filter(pk=request.POST.get('faq_id')).delete()
            messages.success(request, 'FAQ deleted successfully.')
        return redirect('dashboard:admin_faq')

    faqs = FAQ.objects.all().order_by('order', '-created_at')
    return render(request, 'dashboard/admin/faq.html', {
        'faqs': faqs,
    })


@login_required
@require_http_methods(['GET', 'POST'])
def admin_testimonials_view(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add':
            Testimonial.objects.create(
                student_name=request.POST.get('student_name'),
                student_role=request.POST.get('student_role', ''),
                content=request.POST.get('content'),
                rating=int(request.POST.get('rating', 5)),
                is_published=request.POST.get('is_published') == 'on',
            )
            messages.success(request, 'Testimonial added successfully.')
        elif action == 'edit':
            t = get_object_or_404(Testimonial, pk=request.POST.get('testimonial_id'))
            t.student_name = request.POST.get('student_name')
            t.student_role = request.POST.get('student_role', '')
            t.content = request.POST.get('content')
            t.rating = int(request.POST.get('rating', 5))
            t.is_published = request.POST.get('is_published') == 'on'
            if request.FILES.get('avatar'):
                t.avatar = request.FILES['avatar']
            t.save()
            messages.success(request, 'Testimonial updated successfully.')
        elif action == 'delete':
            Testimonial.objects.filter(pk=request.POST.get('testimonial_id')).delete()
            messages.success(request, 'Testimonial deleted successfully.')
        return redirect('dashboard:admin_testimonials')

    testimonials = Testimonial.objects.all().order_by('-created_at')
    return render(request, 'dashboard/admin/testimonials.html', {
        'testimonials': testimonials,
    })


@login_required
@require_http_methods(['GET', 'POST'])
def admin_media_view(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    if request.method == 'POST':
        if request.FILES.get('file'):
            MediaFile.objects.create(
                file=request.FILES['file'],
                title=request.POST.get('title', request.FILES['file'].name),
                description=request.POST.get('description', ''),
                uploaded_by=request.user,
            )
            messages.success(request, 'File uploaded successfully.')
        return redirect('dashboard:admin_media')

    media = MediaFile.objects.select_related('uploaded_by').order_by('-uploaded_at')
    return render(request, 'dashboard/admin/media.html', {
        'media_files': media,
    })


@login_required
@require_http_methods(['GET', 'POST'])
def admin_notifications_view(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    if request.method == 'POST':
        notification_type = request.POST.get('notification_type', 'info')
        title = request.POST.get('title', '')
        message = request.POST.get('message', '')
        link = request.POST.get('link', '')
        recipient_ids = request.POST.getlist('recipients')

        if recipient_ids:
            recipients = User.objects.filter(pk__in=recipient_ids)
        else:
            role = request.POST.get('recipient_role')
            if role:
                recipients = User.objects.filter(role=role)
            else:
                recipients = User.objects.all()

        Notification.objects.bulk_create([
            Notification(
                recipient=r,
                actor=request.user,
                notification_type=notification_type,
                title=title,
                message=message,
                link=link,
            ) for r in recipients
        ])
        messages.success(request, f'Notification sent to {recipients.count()} user(s).')
        return redirect('dashboard:admin_notifications')

    students = User.objects.filter(role='student').order_by('last_name', 'first_name')
    teachers = User.objects.filter(role='teacher').order_by('last_name', 'first_name')
    recent_notifications = Notification.objects.select_related(
        'recipient', 'actor',
    ).order_by('-created_at')[:50]

    return render(request, 'dashboard/admin/notifications.html', {
        'students': students,
        'teachers': teachers,
        'recent_notifications': recent_notifications,
    })
