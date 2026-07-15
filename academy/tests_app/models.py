from django.conf import settings
from django.db import models
from django.utils import timezone

from lessons.models import Lesson


class Quiz(models.Model):
    lesson = models.ForeignKey(
        Lesson, on_delete=models.CASCADE, related_name='quizzes', verbose_name='Lesson',
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='created_quizzes',
        limit_choices_to={'role': 'teacher'}, verbose_name='Teacher',
    )
    title = models.CharField(max_length=200, verbose_name='Title')
    description = models.TextField(blank=True, default='', verbose_name='Description')
    time_limit_minutes = models.PositiveIntegerField(default=10, verbose_name='Time Limit (minutes)')
    passing_score_percent = models.PositiveIntegerField(default=70, verbose_name='Passing Score (%)')
    max_attempts = models.PositiveIntegerField(default=0, verbose_name='Max Attempts (0=unlimited)')
    is_published = models.BooleanField(default=False, verbose_name='Is Published')
    created_at = models.DateTimeField(default=timezone.now, editable=False, verbose_name='Created At')

    class Meta:
        db_table = 'tests_quiz'
        verbose_name = 'Quiz'
        verbose_name_plural = 'Quizzes'
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Question(models.Model):
    class QuestionType(models.TextChoices):
        MULTIPLE_CHOICE = 'multiple_choice', 'Multiple Choice'
        SINGLE_CHOICE = 'single_choice', 'Single Choice'
        TRUE_FALSE = 'true_false', 'True / False'

    quiz = models.ForeignKey(
        Quiz, on_delete=models.CASCADE, related_name='questions', verbose_name='Quiz',
    )
    text = models.TextField(verbose_name='Question Text')
    question_type = models.CharField(
        max_length=20, choices=QuestionType.choices, default=QuestionType.SINGLE_CHOICE, verbose_name='Question Type',
    )
    order = models.PositiveIntegerField(default=0, verbose_name='Order')
    points = models.PositiveIntegerField(default=1, verbose_name='Points')

    class Meta:
        db_table = 'tests_question'
        verbose_name = 'Question'
        verbose_name_plural = 'Questions'
        ordering = ['order', 'pk']

    def __str__(self):
        return self.text[:80]


class Answer(models.Model):
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name='answers', verbose_name='Question',
    )
    text = models.CharField(max_length=500, verbose_name='Answer Text')
    is_correct = models.BooleanField(default=False, verbose_name='Is Correct')

    class Meta:
        db_table = 'tests_answer'
        verbose_name = 'Answer'
        verbose_name_plural = 'Answers'
        ordering = ['pk']

    def __str__(self):
        return self.text[:60]


class QuizAttempt(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='quiz_attempts', verbose_name='Student',
    )
    quiz = models.ForeignKey(
        Quiz, on_delete=models.CASCADE, related_name='attempts', verbose_name='Quiz',
    )
    started_at = models.DateTimeField(default=timezone.now, verbose_name='Started At')
    completed_at = models.DateTimeField(blank=True, null=True, verbose_name='Completed At')
    score = models.PositiveIntegerField(default=0, verbose_name='Score')
    passed = models.BooleanField(default=False, verbose_name='Passed')
    attempt_number = models.PositiveIntegerField(default=1, verbose_name='Attempt Number')

    class Meta:
        db_table = 'tests_attempt'
        verbose_name = 'Quiz Attempt'
        verbose_name_plural = 'Quiz Attempts'
        ordering = ['-started_at']

    def __str__(self):
        return f'{self.student.username} - {self.quiz.title} (#{self.attempt_number})'


class QuizAnswer(models.Model):
    attempt = models.ForeignKey(
        QuizAttempt, on_delete=models.CASCADE, related_name='answers', verbose_name='Attempt',
    )
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name='attempt_answers', verbose_name='Question',
    )
    answer = models.ForeignKey(
        Answer, on_delete=models.SET_NULL, blank=True, null=True, related_name='attempt_answers', verbose_name='Selected Answer',
    )
    is_correct = models.BooleanField(default=False, verbose_name='Is Correct')

    class Meta:
        db_table = 'tests_quiz_answer'
        verbose_name = 'Quiz Answer'
        verbose_name_plural = 'Quiz Answers'
        unique_together = ('attempt', 'question')

    def __str__(self):
        return f'Q{self.question_id}: {"✓" if self.is_correct else "✗"}'
