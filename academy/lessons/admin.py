from django.contrib import admin

from .models import Lesson, LessonProgress, LessonResource


class LessonResourceInline(admin.TabularInline):
    model = LessonResource
    extra = 0
    fields = ('title', 'file', 'file_type')


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'module', 'duration_minutes',
        'is_free', 'is_published', 'order', 'created_at',
    )
    list_filter = ('is_published', 'is_free', 'module__course', 'created_at')
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}
    autocomplete_fields = ('module',)
    inlines = [LessonResourceInline]
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': ('module', 'title', 'slug', 'content'),
        }),
        ('Video', {
            'fields': ('video_url', 'duration_minutes'),
        }),
        ('Settings', {
            'fields': ('order', 'is_free', 'is_published'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
        }),
    )


@admin.register(LessonResource)
class LessonResourceAdmin(admin.ModelAdmin):
    list_display = ('title', 'lesson', 'file_type', 'created_at')
    list_filter = ('file_type',)
    search_fields = ('title', 'lesson__title')
    readonly_fields = ('created_at',)


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = (
        'student', 'lesson', 'is_completed',
        'completed_at', 'time_spent_minutes',
    )
    list_filter = ('is_completed', 'completed_at')
    search_fields = ('student__username', 'lesson__title')
    readonly_fields = ('completed_at',)
