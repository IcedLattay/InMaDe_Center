from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.urls import reverse
from django.http import JsonResponse

from .models import Notification


@login_required
def notifications_list(request):
    """List notifications for the current user."""
    qs = Notification.objects.filter(user=request.user).order_by('-created_at')
    return render(request, "notifications/list.html", {"notifications": qs})


@login_required
def notifications_api(request):
    """API endpoint to fetch user's notifications as JSON."""
    limit = int(request.GET.get('limit', 5))
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')[:limit]
    
    data = {
        'notifications': [
            {
                'id': n.id,
                'type': n.type,
                'title': n.title,
                'message': n.message,
                'order_ref': n.order_ref,
                'is_read': n.is_read,
                'created_at': n.created_at.strftime('%b %d, %Y %I:%M %p'),
                'type_display': dict(n.TYPE_CHOICES).get(n.type, n.type),
            }
            for n in notifications
        ],
        'unread_count': Notification.objects.filter(user=request.user, is_read=False).count(),
        'total_count': Notification.objects.filter(user=request.user).count(),
    }
    return JsonResponse(data)


@login_required
@require_POST
def mark_read(request):
    """Mark one or many notifications as read.

    Accepts POST with `ids` (comma-separated) or `all=true` to mark all read.
    """
    ids = request.POST.get("ids")
    if request.POST.get("all") == "true":
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    elif ids:
        id_list = [int(i) for i in ids.split(",") if i.isdigit()]
        Notification.objects.filter(user=request.user, id__in=id_list).update(is_read=True)

    # If AJAX request, return JSON; otherwise redirect
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success'})
    return redirect(reverse("core:notifications_list"))