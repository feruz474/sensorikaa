import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .models import Notification


@login_required
@require_http_methods(['GET'])
def notification_list_view(request):
    notifications = Notification.objects.filter(recipient=request.user)
    paginator = Paginator(notifications, 20)
    page = request.GET.get('page')
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    return render(request, 'notifications/notification_list.html', {
        'page_obj': page_obj,
    })


@login_required
@require_http_methods(['POST'])
def mark_as_read_view(request):
    body = request.body
    try:
        data = json.loads(body) if body else {}
    except json.JSONDecodeError:
        data = {}

    notification_ids = data.get('ids', [])
    notification_id = data.get('id')

    if notification_id:
        notification_ids = [notification_id]

    if notification_ids:
        Notification.objects.filter(
            pk__in=notification_ids, recipient=request.user, is_read=False,
        ).update(is_read=True)
        return JsonResponse({'status': 'ok', 'marked': len(notification_ids)})

    return JsonResponse({'status': 'error', 'message': 'No IDs provided'}, status=400)


@login_required
@require_http_methods(['POST'])
def mark_all_read_view(request):
    count = Notification.objects.filter(
        recipient=request.user, is_read=False,
    ).update(is_read=True)
    messages.success(request, f'{count} notification(s) marked as read.')
    return redirect('notifications:list')


@login_required
@require_http_methods(['GET'])
def notification_count_view(request):
    count = Notification.objects.filter(
        recipient=request.user, is_read=False,
    ).count()
    return JsonResponse({'count': count})
