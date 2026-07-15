from django.contrib import admin

from .models import Invoice, Payment


class InvoiceInline(admin.StackedInline):
    model = Invoice
    extra = 0
    readonly_fields = ('invoice_number', 'issued_date', 'paid_date')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'amount', 'currency', 'payment_method', 'status', 'created_at', 'paid_at')
    list_filter = ('status', 'payment_method', 'currency', 'created_at')
    search_fields = ('student__username', 'student__first_name', 'student__last_name', 'transaction_id')
    date_hierarchy = 'created_at'
    autocomplete_fields = ('student', 'course')
    readonly_fields = ('transaction_id', 'created_at', 'updated_at')
    inlines = [InvoiceInline]

    fieldsets = (
        (None, {
            'fields': ('student', 'course', 'amount', 'currency', 'payment_method'),
        }),
        ('Transaction', {
            'fields': ('transaction_id', 'status', 'paid_at'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    actions = ['mark_completed', 'mark_refunded']

    @admin.action(description='Mark selected payments as completed')
    def mark_completed(self, request, queryset):
        updated = queryset.update(status=Payment.Status.COMPLETED, paid_at=admin.utils.timezone.now())
        self.message_user(request, f'{updated} payment(s) marked as completed.')

    @admin.action(description='Mark selected payments as refunded')
    def mark_refunded(self, request, queryset):
        updated = queryset.update(status=Payment.Status.REFUNDED)
        self.message_user(request, f'{updated} payment(s) marked as refunded.')


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('invoice_number', 'payment', 'issued_date', 'due_date', 'paid_date')
    list_filter = ('issued_date', 'due_date')
    search_fields = ('invoice_number', 'payment__student__username')
    date_hierarchy = 'issued_date'
    readonly_fields = ('invoice_number',)
