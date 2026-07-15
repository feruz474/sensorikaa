from django.contrib import admin

from .models import Homework, HomeworkSubmission


class HomeworkSubmissionInline(admin.TabularInline):
    model = HomeworkSubmission
    extra = 0
    fields = ('student', 'file', 'score', 'is_graded', 'submitted_at')
    readonly_fields = ('submitted_at',)
    autocomplete_fields = ('student',)


@admin.register(Homework)
class HomeworkAdmin(admin.ModelAdmin):
    list_display = ('title', 'lesson', 'teacher', 'due_date', 'max_score', 'is_published', 'created_at')
    list_filter = ('is_published', 'due_date', 'created_at')
    search_fields = ('title', 'description', 'lesson__title')
    autocomplete_fields = ('lesson', 'teacher')
    inlines = [HomeworkSubmissionInline]
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': ('lesson', 'teacher', 'title', 'description'),
        }),
        ('Grading', {
            'fields': ('due_date', 'max_score'),
        }),
        ('Settings', {
            'fields': ('is_published',),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
        }),
    )


@admin.register(HomeworkSubmission)
class HomeworkSubmissionAdmin(admin.ModelAdmin):
    list_display = ('homework', 'student', 'score', 'is_graded', 'submitted_at', 'graded_at')
    list_filter = ('is_graded', 'submitted_at', 'graded_at')
    search_fields = ('homework__title', 'student__username', 'content')
    autocomplete_fields = ('homework', 'student', 'grader')
    readonly_fields = ('submitted_at', 'graded_at')
    fieldsets = (
        (None, {
            'fields': ('homework', 'student', 'file', 'content'),
        }),
        ('Grading', {
            'fields': ('score', 'feedback', 'is_graded', 'graded_at', 'grader'),
        }),
        ('Timestamps', {
            'fields': ('submitted_at',),
        }),
    )
