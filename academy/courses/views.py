from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.views.decorators.http import require_http_methods

from .forms import CourseEnrollForm, CourseSearchForm
from .models import Category, Course, Enrollment


@require_http_methods(['GET'])
def course_list_view(request):
    courses = Course.objects.filter(is_published=True).select_related('category', 'teacher')
    form = CourseSearchForm(request.GET or None)

    if form.is_valid():
        q = form.cleaned_data.get('q')
        category_slug = form.cleaned_data.get('category')
        difficulty = form.cleaned_data.get('difficulty')

        if q:
            courses = courses.filter(title__icontains=q)
        if category_slug:
            courses = courses.filter(category__slug=category_slug)
        if difficulty:
            courses = courses.filter(difficulty=difficulty)

    categories = Category.objects.all()
    paginator = Paginator(courses, 9)
    page = request.GET.get('page')
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    return render(request, 'courses/course_list.html', {
        'page_obj': page_obj,
        'form': form,
        'categories': categories,
    })


@require_http_methods(['GET'])
def course_detail_view(request, slug):
    course = get_object_or_404(
        Course.objects.select_related('category', 'teacher').prefetch_related('modules'),
        slug=slug, is_published=True,
    )
    is_enrolled = False
    if request.user.is_authenticated:
        is_enrolled = Enrollment.objects.filter(
            student=request.user, course=course,
        ).exists()

    return render(request, 'courses/course_detail.html', {
        'course': course,
        'is_enrolled': is_enrolled,
        'enroll_form': CourseEnrollForm(initial={'course_id': course.pk}),
    })


@login_required
@require_http_methods(['POST'])
def course_enroll_view(request):
    form = CourseEnrollForm(data=request.POST)
    if not form.is_valid():
        messages.error(request, 'Please agree to the terms and conditions.')
        return redirect('courses:list')

    course = get_object_or_404(
        Course, pk=form.cleaned_data['course_id'], is_published=True,
    )

    if Enrollment.objects.filter(student=request.user, course=course).exists():
        messages.warning(request, 'You are already enrolled in this course.')
        return redirect('courses:detail', slug=course.slug)

    with transaction.atomic():
        Enrollment.objects.create(student=request.user, course=course)
        Course.objects.filter(pk=course.pk).update(
            students_count=F('students_count') + 1,
        )

    messages.success(request, f'Successfully enrolled in {course.title}!')
    return redirect('courses:detail', slug=course.slug)


@login_required
@require_http_methods(['GET'])
def my_courses_view(request):
    enrollments = Enrollment.objects.filter(
        student=request.user,
    ).select_related('course', 'course__category', 'course__teacher').order_by('-enrolled_at')

    return render(request, 'courses/my_courses.html', {
        'enrollments': enrollments,
    })
