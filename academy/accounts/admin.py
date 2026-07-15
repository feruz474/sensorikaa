from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        'username', 'email', 'role', 'phone',
        'is_active', 'is_staff', 'date_joined',
    )
    list_filter = (
        'role', 'is_active', 'is_staff', 'is_superuser',
        'date_joined',
    )
    search_fields = (
        'username', 'email', 'phone',
        'first_name', 'last_name',
    )
    ordering = ('-date_joined',)

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {
            'fields': (
                'first_name', 'last_name', 'email',
                'phone', 'avatar', 'bio', 'date_of_birth',
            ),
        }),
        ('Permissions', {
            'fields': (
                'role', 'is_active', 'is_staff',
                'is_superuser', 'groups', 'user_permissions',
            ),
        }),
        ('Important Dates', {
            'fields': ('last_login', 'date_joined', 'created_at', 'updated_at'),
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username', 'email', 'role',
                'password1', 'password2',
            ),
        }),
    )

    readonly_fields = ('created_at', 'updated_at', 'last_login', 'date_joined')
