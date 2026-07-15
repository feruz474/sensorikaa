from django.contrib import admin

from .models import Answer, Question, Quiz, QuizAnswer, QuizAttempt


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 2
    fields = ('text', 'is_correct')


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 0
    fields = ('text', 'question_type', 'order', 'points')
    show_change_link = True


class QuizAnswerInline(admin.TabularInline):
    model = QuizAnswer
    extra = 0
    fields = ('question', 'answer', 'is_correct')
    readonly_fields = ('is_correct',)
    autocomplete_fields = ('question', 'answer')


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'lesson', 'time_limit_minutes', 'passing_score_percent', 'max_attempts', 'is_published', 'created_at')
    list_filter = ('is_published', 'created_at')
    search_fields = ('title', 'description', 'lesson__title')
    autocomplete_fields = ('lesson', 'teacher')
    inlines = [QuestionInline]
    readonly_fields = ('created_at',)
    fieldsets = (
        (None, {
            'fields': ('lesson', 'teacher', 'title', 'description'),
        }),
        ('Settings', {
            'fields': ('time_limit_minutes', 'passing_score_percent', 'max_attempts', 'is_published'),
        }),
        ('Timestamps', {
            'fields': ('created_at',),
        }),
    )


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text_short', 'quiz', 'question_type', 'order', 'points')
    list_filter = ('question_type',)
    search_fields = ('text', 'quiz__title')
    autocomplete_fields = ('quiz',)
    inlines = [AnswerInline]

    @admin.display(description='Question')
    def text_short(self, obj):
        return obj.text[:80]


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('text', 'question', 'is_correct')
    list_filter = ('is_correct',)
    search_fields = ('text', 'question__text')
    autocomplete_fields = ('question',)


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('student', 'quiz', 'attempt_number', 'score', 'passed', 'started_at', 'completed_at')
    list_filter = ('passed', 'started_at')
    search_fields = ('student__username', 'quiz__title')
    autocomplete_fields = ('student', 'quiz')
    readonly_fields = ('started_at', 'completed_at')
    inlines = [QuizAnswerInline]
    fieldsets = (
        (None, {
            'fields': ('student', 'quiz', 'attempt_number'),
        }),
        ('Results', {
            'fields': ('score', 'passed'),
        }),
        ('Timestamps', {
            'fields': ('started_at', 'completed_at'),
        }),
    )


@admin.register(QuizAnswer)
class QuizAnswerAdmin(admin.ModelAdmin):
    list_display = ('attempt', 'question', 'answer', 'is_correct')
    list_filter = ('is_correct',)
    search_fields = ('attempt__student__username', 'question__text')
    autocomplete_fields = ('attempt', 'question', 'answer')
    readonly_fields = ('is_correct',)
