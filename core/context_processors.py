def notifications(request):
    """Add unread notification count for the authenticated user to template context."""
    if not request.user or not request.user.is_authenticated:
        return {'unread_notification_count': 0}
    try:
        count = request.user.notifications.filter(is_read=False).count()
    except Exception:
        count = 0
    return {'unread_notification_count': count}
