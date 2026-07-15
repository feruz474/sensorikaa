from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from lessons.models import Lesson
from .forms import QuizForm
from .models import Answer, Question, Quiz, QuizAnswer, QuizAttempt


@require_http_methods(['GET'])
def quiz_list_view(request, lesson_id=None, course_slug=None):
    if lesson_id:
        lesson = get_object_or_404(Lesson, pk=lesson_id, is_published=True)
        quizzes = Quiz.objects.filter(lesson=lesson, is_published=True)
        context = {'lesson': lesson, 'quizzes': quizzes}
    elif course_slug:
        quizzes = Quiz.objects.filter(
            lesson__module__course__slug=course_slug, is_published=True,
        ).select_related('lesson__module__course')
        context = {'course_slug': course_slug, 'quizzes': quizzes}
    else:
        quizzes = Quiz.objects.filter(is_published=True).select_related('lesson__module__course')
        context = {'quizzes': quizzes}

    return render(request, 'tests_app/quiz_list.html', context)


@require_http_methods(['GET'])
def quiz_detail_view(request, pk):
    quiz = get_object_or_404(
        Quiz.objects.select_related('lesson__module__course', 'teacher'),
        pk=pk, is_published=True,
    )

    attempts_count = 0
    last_attempt = None
    if request.user.is_authenticated:
        attempts = QuizAttempt.objects.filter(student=request.user, quiz=quiz)
        attempts_count = attempts.count()
        last_attempt = attempts.order_by('-started_at').first()

    return render(request, 'tests_app/quiz_detail.html', {
        'quiz': quiz,
        'attempts_count': attempts_count,
        'last_attempt': last_attempt,
    })


@login_required
@require_http_methods(['GET', 'POST'])
def start_quiz_view(request, quiz_id):
    quiz = get_object_or_404(Quiz, pk=quiz_id, is_published=True)

    if request.user.is_teacher:
        messages.error(request, 'Teachers cannot take quizzes.')
        return redirect('tests_app:detail', pk=quiz_id)

    attempts = QuizAttempt.objects.filter(student=request.user, quiz=quiz)
    attempt_count = attempts.count()

    if quiz.max_attempts > 0 and attempt_count >= quiz.max_attempts:
        messages.error(request, 'You have reached the maximum number of attempts for this quiz.')
        return redirect('tests_app:detail', pk=quiz_id)

    attempt = QuizAttempt.objects.create(
        student=request.user,
        quiz=quiz,
        attempt_number=attempt_count + 1,
    )

    return redirect('tests_app:take', attempt_id=attempt.pk)


@login_required
@require_http_methods(['GET', 'POST'])
def take_quiz_view(request, attempt_id):
    attempt = get_object_or_404(
        QuizAttempt.objects.select_related('quiz__lesson__module__course'),
        pk=attempt_id, student=request.user,
    )

    if attempt.completed_at:
        messages.warning(request, 'This attempt has already been completed.')
        return redirect('tests_app:result', attempt_id=attempt.pk)

    quiz = attempt.quiz
    questions = Question.objects.filter(quiz=quiz).order_by('order', 'pk').prefetch_related('answers')

    if request.method == 'POST':
        form = QuizForm(questions, data=request.POST)
        if form.is_valid():
            selected = form.get_selected_answers()
            total_points = 0
            earned_points = 0

            for q in questions:
                answer_ids = selected.get(q.pk)
                correct_answers = list(q.answers.filter(is_correct=True).values_list('pk', flat=True))

                if not answer_ids:
                    is_correct = False
                elif q.question_type == Question.QuestionType.MULTIPLE_CHOICE:
                    is_correct = sorted(answer_ids) == sorted(correct_answers)
                else:
                    is_correct = answer_ids == (correct_answers[0] if correct_answers else None)

                ans_obj = None
                if answer_ids and not isinstance(answer_ids, list):
                    ans_obj = Answer.objects.filter(pk=answer_ids).first()

                QuizAnswer.objects.create(
                    attempt=attempt,
                    question=q,
                    answer=ans_obj,
                    is_correct=is_correct,
                )

                total_points += q.points
                if is_correct:
                    earned_points += q.points

            attempt.score = earned_points
            attempt.completed_at = timezone.now()

            max_possible = total_points or 1
            pct = int((earned_points / max_possible) * 100)
            attempt.passed = pct >= quiz.passing_score_percent
            attempt.save()

            messages.success(request, 'Quiz completed!')
            return redirect('tests_app:result', attempt_id=attempt.pk)
    else:
        form = QuizForm(questions)

    return render(request, 'tests_app/take_quiz.html', {
        'attempt': attempt,
        'quiz': quiz,
        'form': form,
    })


@login_required
@require_http_methods(['GET'])
def quiz_result_view(request, attempt_id):
    attempt = get_object_or_404(
        QuizAttempt.objects.select_related('quiz__lesson__module__course'),
        pk=attempt_id, student=request.user,
    )

    answers = QuizAnswer.objects.filter(attempt=attempt).select_related(
        'question', 'answer',
    ).order_by('question__order', 'question__pk')

    total_points = sum(a.question.points for a in answers)
    earned_points = sum(a.question.points for a in answers if a.is_correct)

    return render(request, 'tests_app/quiz_result.html', {
        'attempt': attempt,
        'answers': answers,
        'total_points': total_points,
        'earned_points': earned_points,
    })


@login_required
@require_http_methods(['GET'])
def my_results_view(request):
    attempts = QuizAttempt.objects.filter(
        student=request.user,
    ).select_related('quiz__lesson__module__course').order_by('-started_at')

    return render(request, 'tests_app/my_results.html', {
        'attempts': attempts,
    })
