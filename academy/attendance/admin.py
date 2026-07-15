from django.contrib import admin

from .models import AttendanceRecord


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'lesson', 'date', 'status', 'marked_by', 'created_at')
    list_filter = ('status', 'date', 'course')
    search_fields = ('student__username', 'student__first_name', 'student__last_name', 'notes')
    date_hierarchy = 'date'
    autocomplete_fields = ('student', 'course', 'lesson', 'marked_by')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        (None, {
            'fields': ('student', 'course', 'lesson', 'date', 'status'),
        }),
        ('Marking', {
            'fields': ('marked_by', 'notes'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
