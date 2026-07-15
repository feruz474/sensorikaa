from django.contrib import admin

from .models import Certificate, CertificateTemplate


@admin.register(CertificateTemplate)
class CertificateTemplateAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name',)
    readonly_fields = ('created_at',)


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'certificate_id', 'issued_date', 'is_verified')
    list_filter = ('is_verified', 'issued_date', 'course')
    search_fields = ('student__username', 'student__first_name', 'student__last_name', 'certificate_id')
    date_hierarchy = 'issued_date'
    autocomplete_fields = ('student', 'course', 'template')
    readonly_fields = ('certificate_id',)
