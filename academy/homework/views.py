from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from lessons.models import Lesson
from .forms import HomeworkGradeForm, HomeworkSubmissionForm
from .models import Homework, HomeworkSubmission


@require_http_methods(['GET'])
def homework_list_view(request, lesson_id=None, course_slug=None):
    if lesson_id:
        lesson = get_object_or_404(Lesson, pk=lesson_id, is_published=True)
        homeworks = Homework.objects.filter(lesson=lesson, is_published=True)
        context = {'lesson': lesson, 'homeworks': homeworks}
    elif course_slug:
        homeworks = Homework.objects.filter(
            lesson__module__course__slug=course_slug, is_published=True,
        ).select_related('lesson__module__course')
        context = {'course_slug': course_slug, 'homeworks': homeworks}
    else:
        homeworks = Homework.objects.filter(is_published=True).select_related('lesson__module__course')
        context = {'homeworks': homeworks}

    return render(request, 'homework/homework_list.html', context)


@require_http_methods(['GET'])
def homework_detail_view(request, pk):
    homework = get_object_or_404(
        Homework.objects.select_related('lesson__module__course', 'teacher'),
        pk=pk, is_published=True,
    )

    submission = None
    if request.user.is_authenticated and not request.user.is_teacher:
        submission = HomeworkSubmission.objects.filter(
            homework=homework, student=request.user,
        ).first()

    return render(request, 'homework/homework_detail.html', {
        'homework': homework,
        'submission': submission,
        'submit_form': HomeworkSubmissionForm(),
    })


@login_required
@require_http_methods(['POST'])
def submit_homework_view(request, homework_id):
    homework = get_object_or_404(Homework, pk=homework_id, is_published=True)

    if request.user.is_teacher:
        messages.error(request, 'Teachers cannot submit homework.')
        return redirect('homework:detail', pk=homework_id)

    existing = HomeworkSubmission.objects.filter(
        homework=homework, student=request.user,
    ).first()
    if existing and existing.is_graded:
        messages.warning(request, 'This homework has already been graded and cannot be resubmitted.')
        return redirect('homework:detail', pk=homework_id)

    form = HomeworkSubmissionForm(request.POST, request.FILES)
    if form.is_valid():
        if existing:
            submission = existing
            submission.file = form.cleaned_data.get('file') or submission.file
            submission.content = form.cleaned_data.get('content')
            submission.submitted_at = timezone.now()
            submission.save()
            messages.success(request, 'Submission updated successfully.')
        else:
            submission = form.save(commit=False)
            submission.homework = homework
            submission.student = request.user
            submission.save()
            messages.success(request, 'Homework submitted successfully.')
    else:
        for err in form.errors.values():
            messages.error(request, err)

    return redirect('homework:detail', pk=homework_id)


@login_required
@require_http_methods(['GET', 'POST'])
def grade_homework_view(request, submission_id):
    submission = get_object_or_404(
        HomeworkSubmission.objects.select_related('homework', 'student'),
        pk=submission_id,
    )

    if request.user != submission.homework.teacher and not request.user.is_admin_role:
        messages.error(request, 'You are not authorized to grade this submission.')
        return redirect('homework:detail', pk=submission.homework_id)

    if request.method == 'POST':
        form = HomeworkGradeForm(
            max_score=submission.homework.max_score, data=request.POST,
        )
        if form.is_valid():
            submission.score = form.cleaned_data['score']
            submission.feedback = form.cleaned_data['feedback']
            submission.is_graded = True
            submission.graded_at = timezone.now()
            submission.grader = request.user
            submission.save()
            messages.success(request, 'Submission graded successfully.')
            return redirect('homework:detail', pk=submission.homework_id)
    else:
        form = HomeworkGradeForm(max_score=submission.homework.max_score)

    return render(request, 'homework/grade_form.html', {
        'submission': submission,
        'form': form,
    })


@login_required
@require_http_methods(['GET'])
def my_submissions_view(request):
    submissions = HomeworkSubmission.objects.filter(
        student=request.user,
    ).select_related('homework__lesson__module__course').order_by('-submitted_at')

    return render(request, 'homework/my_submissions.html', {
        'submissions': submissions,
    })
