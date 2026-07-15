from django.contrib import admin

from .models import Category, Course, CourseModule, Enrollment


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'icon', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at',)


class CourseModuleInline(admin.TabularInline):
    model = CourseModule
    extra = 0
    fields = ('title', 'order', 'created_at')
    readonly_fields = ('created_at',)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'category', 'teacher', 'difficulty', 'price',
        'is_published', 'is_featured', 'students_count', 'rating',
        'created_at',
    )
    list_filter = (
        'is_published', 'is_featured', 'difficulty', 'category',
        'created_at',
    )
    search_fields = ('title', 'short_description', 'description')
    prepopulated_fields = {'slug': ('title',)}
    autocomplete_fields = ('category', 'teacher')
    inlines = [CourseModuleInline]
    readonly_fields = ('students_count', 'rating', 'created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': (
                'title', 'slug', 'category', 'teacher',
                'description', 'short_description',
            ),
        }),
        ('Pricing', {
            'fields': ('price', 'discount_price'),
        }),
        ('Details', {
            'fields': ('duration_weeks', 'difficulty', 'thumbnail'),
        }),
        ('Content', {
            'fields': ('curriculum', 'requirements'),
        }),
        ('Status', {
            'fields': (
                'is_published', 'is_featured',
                'students_count', 'rating',
            ),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
        }),
    )


@admin.register(CourseModule)
class CourseModuleAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order', 'created_at')
    list_filter = ('course',)
    search_fields = ('title', 'course__title')
    readonly_fields = ('created_at',)


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = (
        'student', 'course', 'enrolled_at',
        'is_completed', 'completed_at', 'progress_percent',
    )
    list_filter = ('is_completed', 'enrolled_at', 'course')
    search_fields = ('student__username', 'course__title')
    readonly_fields = ('enrolled_at', 'completed_at')
