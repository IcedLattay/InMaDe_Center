from django.db import models


class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Notification(models.Model):
    TYPE_CHOICES = [
        ("order_placed", "Order Placed"),
        ("order_processing", "Order Processing"),
        ("order_processed", "Order Processed"),
        ("order_claimed", "Order Claimed"),
        ("payment_verified", "Payment Verified"),
        ("payment_rejected", "Payment Rejected"),
        ("stock_available", "Stock Available"),
        ("announcement", "Announcement"),
    ]

    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="announcement")
    title = models.CharField(max_length=200)
    message = models.TextField()
    order_ref = models.CharField(max_length=20, null=True, blank=True)
    product_id = models.IntegerField(null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"Notification({self.user}, {self.type}, {self.title})"
