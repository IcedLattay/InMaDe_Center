from django.contrib.auth import get_user_model
from .models import Notification

User = get_user_model()


def create_notification(user, type, title, message, order_ref=None, product_id=None):
    """Create a notification for a user."""
    if user is None:
        return None
    return Notification.objects.create(
        user=user,
        type=type,
        title=title,
        message=message,
        order_ref=order_ref,
        product_id=product_id,
    )


def notify_staff_all(type, title, message, order_ref=None, product_id=None):
    """Create a notification for all staff users."""
    staff = User.objects.filter(is_staff=True)
    notifications = []
    for u in staff:
        notifications.append(create_notification(u, type, title, message, order_ref, product_id))
    return notifications
