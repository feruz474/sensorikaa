from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from courses.models import Course, CourseModule, Enrollment
from .forms import LessonNoteForm
from .models import Lesson, LessonProgress


@require_http_methods(['GET'])
def lesson_detail_view(request, slug):
    lesson = get_object_or_404(
        Lesson.objects.select_related('module__course'),
        slug=slug, is_published=True,
    )

    course = lesson.module.course
    is_enrolled = False

    if not lesson.is_free:
        if not request.user.is_authenticated:
            messages.warning(request, 'Please log in to access this lesson.')
            return redirect('accounts:login')
        is_enrolled = Enrollment.objects.filter(
            student=request.user, course=course,
        ).exists()
        if not is_enrolled:
            messages.error(request, 'You are not enrolled in this course.')
            return redirect('courses:detail', slug=course.slug)
    elif request.user.is_authenticated:
        is_enrolled = Enrollment.objects.filter(
            student=request.user, course=course,
        ).exists()

    progress = None
    if request.user.is_authenticated:
        progress = LessonProgress.objects.filter(
            student=request.user, lesson=lesson,
        ).first()

    all_lessons = Lesson.objects.filter(
        module=lesson.module, is_published=True,
    ).order_by('order', 'created_at')

    prev_lesson = None
    next_lesson = None
    lesson_list = list(all_lessons)
    for i, l in enumerate(lesson_list):
        if l.pk == lesson.pk:
            if i > 0:
                prev_lesson = lesson_list[i - 1]
            if i < len(lesson_list) - 1:
                next_lesson = lesson_list[i + 1]
            break

    return render(request, 'lessons/lesson_detail.html', {
        'lesson': lesson,
        'course': course,
        'is_enrolled': is_enrolled,
        'progress': progress,
        'prev_lesson': prev_lesson,
        'next_lesson': next_lesson,
        'note_form': LessonNoteForm(initial={'lesson_id': lesson.pk}),
    })


@require_http_methods(['GET'])
def lesson_list_view(request, module_id):
    module = get_object_or_404(
        CourseModule.objects.select_related('course'),
        pk=module_id,
    )

    lessons = Lesson.objects.filter(
        module=module, is_published=True,
    ).order_by('order', 'created_at')

    return render(request, 'lessons/lesson_list.html', {
        'module': module,
        'course': module.course,
        'lessons': lessons,
    })


@login_required
@require_http_methods(['POST'])
def mark_complete_view(request, slug):
    lesson_id = request.POST.get('lesson_id')
    time_spent = request.POST.get('time_spent_minutes', 0)

    lesson = get_object_or_404(Lesson, pk=lesson_id, is_published=True)

    try:
        time_spent = int(time_spent)
    except (TypeError, ValueError):
        time_spent = 0

    progress, created = LessonProgress.objects.get_or_create(
        student=request.user,
        lesson=lesson,
        defaults={
            'is_completed': True,
            'completed_at': timezone.now(),
            'time_spent_minutes': time_spent,
        },
    )

    if not progress.is_completed:
        progress.is_completed = True
        progress.completed_at = timezone.now()
        progress.time_spent_minutes = max(progress.time_spent_minutes, time_spent)
        progress.save()

    _update_course_progress(request.user, lesson.module.course)

    messages.success(request, f'Lesson "{lesson.title}" marked as complete!')
    return redirect('lessons:detail', slug=lesson.slug)


def _update_course_progress(student, course):
    total_lessons = Lesson.objects.filter(
        module__course=course, is_published=True,
    ).count()
    if total_lessons == 0:
        return

    completed_lessons = LessonProgress.objects.filter(
        student=student,
        lesson__module__course=course,
        is_completed=True,
    ).values('lesson').distinct().count()

    progress_pct = int((completed_lessons / total_lessons) * 100)
    progress_pct = min(progress_pct, 100)

    enrollment = Enrollment.objects.filter(student=student, course=course).first()
    if enrollment:
        enrollment.progress_percent = progress_pct
        if progress_pct == 100 and not enrollment.is_completed:
            enrollment.is_completed = True
            enrollment.completed_at = timezone.now()
        enrollment.save()
