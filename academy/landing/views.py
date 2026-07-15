from django.shortcuts import render

from accounts.models import User
from certificates.models import Certificate
from courses.models import Course
from dashboard.models import FAQ, Testimonial


def home_view(request):
    featured_courses = Course.objects.filter(is_published=True)[:6]
    testimonials = Testimonial.objects.filter(is_published=True)[:4]
    faqs = FAQ.objects.filter(is_published=True)[:6]
    teachers = User.objects.filter(role='teacher')
    student_count = User.objects.filter(role='student').count()
    course_count = Course.objects.filter(is_published=True).count()
    teacher_count = teachers.count()
    graduate_count = Certificate.objects.count()

    context = {
        'featured_courses': featured_courses,
        'testimonials': testimonials,
        'faqs': faqs,
        'teachers': teachers,
        'student_count': student_count,
        'course_count': course_count,
        'teacher_count': teacher_count,
        'graduate_count': graduate_count,
    }
    return render(request, 'landing/home.html', context)


def about_view(request):
    return render(request, 'landing/about.html')


def contact_view(request):
    return render(request, 'landing/contact.html')


def info_page_view(request, slug):
    title = slug.replace('-', ' ').title()
    prefix_text = "Sun'iy intellekt va istiqbolli yo'nalishlar olamida"
    
    context = {
        'title': title,
        'slug': slug,
        'prefix_text': prefix_text
    }
    # For now utilizing a generic styled layout 
    return render(request, 'landing/info.html', context)
