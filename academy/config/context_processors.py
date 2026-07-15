from django.conf import settings
from notifications.models import Notification


def site_settings(request):
    return {
        'SITE_NAME': 'AI Academy',
        'SITE_DESCRIPTION': 'Master Artificial Intelligence with Industry Experts',
        'CONTACT_EMAIL': 'info@aiacademy.com',
        'CONTACT_PHONE': '+1 (555) 123-4567',
        'CONTACT_ADDRESS': '123 AI Innovation Drive, Tech City, TC 10001',
    }


def notification_count(request):
    if request.user.is_authenticated:
        count = Notification.objects.filter(
            recipient=request.user,
            is_read=False
        ).count()
        return {'unread_notifications': count}
    return {'unread_notifications': 0}


def theme_mode(request):
    theme = request.COOKIES.get('theme', 'light')
    return {'current_theme': theme}
