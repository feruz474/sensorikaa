from django.urls import path

from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.home_view, name='home'),

    # Student
    path('student/', views.student_dashboard_view, name='student_dashboard'),
    path('student/courses/', views.student_courses_view, name='student_courses'),
    path('student/lessons/', views.student_lessons_view, name='student_lessons'),
    path('student/homework/', views.student_homework_view, name='student_homework'),
    path('student/tests/', views.student_tests_view, name='student_tests'),
    path('student/certificates/', views.student_certificates_view, name='student_certificates'),
    path('student/attendance/', views.student_attendance_view, name='student_attendance'),
    path('student/payments/', views.student_payments_view, name='student_payments'),
    path('student/messages/', views.student_messages_view, name='student_messages'),
    path('student/calendar/', views.student_calendar_view, name='student_calendar'),
    path('student/downloads/', views.student_downloads_view, name='student_downloads'),
    path('student/settings/', views.student_settings_view, name='student_settings'),
    path('student/profile/', views.student_profile_view, name='student_profile'),

    # Teacher
    path('teacher/', views.teacher_dashboard_view, name='teacher_dashboard'),
    path('teacher/students/', views.teacher_students_view, name='teacher_students'),
    path('teacher/courses/', views.teacher_courses_view, name='teacher_courses'),
    path('teacher/lessons/', views.teacher_lessons_view, name='teacher_lessons'),
    path('teacher/homework/', views.teacher_homework_view, name='teacher_homework'),
    path('teacher/tests/', views.teacher_tests_view, name='teacher_tests'),
    path('teacher/attendance/', views.teacher_attendance_view, name='teacher_attendance'),
    path('teacher/analytics/', views.teacher_analytics_view, name='teacher_analytics'),
    path('teacher/messages/', views.teacher_messages_view, name='teacher_messages'),

    # Admin
    path('admin/', views.admin_dashboard_view, name='admin_dashboard'),
    path('admin/students/', views.admin_students_view, name='admin_students'),
    path('admin/teachers/', views.admin_teachers_view, name='admin_teachers'),
    path('admin/courses/', views.admin_courses_view, name='admin_courses'),
    path('admin/lessons/', views.admin_lessons_view, name='admin_lessons'),
    path('admin/payments/', views.admin_payments_view, name='admin_payments'),
    path('admin/certificates/', views.admin_certificates_view, name='admin_certificates'),
    path('admin/analytics/', views.admin_analytics_view, name='admin_analytics'),
    path('admin/settings/', views.admin_settings_view, name='admin_settings'),
    path('admin/faq/', views.admin_faq_view, name='admin_faq'),
    path('admin/testimonials/', views.admin_testimonials_view, name='admin_testimonials'),
    path('admin/media/', views.admin_media_view, name='admin_media'),
    path('admin/notifications/', views.admin_notifications_view, name='admin_notifications'),
]
