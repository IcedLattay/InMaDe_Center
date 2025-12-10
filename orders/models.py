from django.db import models
from django.conf import settings
from core.models import TimestampedModel
from catalog.models import Product
from decimal import Decimal
import secrets

class Order(TimestampedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        PROCESSED = "processed", "Processed"
        CANCELLED = "cancelled", "Cancelled"

    class PaymentMethod(models.TextChoices):
        GCASH = "gcash", "GCash"
        PAYMAYA = "paymaya", "PayMaya"
        ONSITE = "onsite", "Pay Onsite (Accounting Office)"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders"
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    payment_method = models.CharField(
        max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.GCASH
    )
    transaction_id = models.CharField(max_length=64, blank=True)
    order_ref = models.CharField(max_length=20, unique=True, blank=True)
    claim_token = models.CharField(max_length=8, unique=True, null=True, blank=True)
    is_claimed = models.BooleanField(default=False)
    claimed_at = models.DateTimeField(null=True, blank=True)
    claimed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="claimed_orders"
    )
    payment_receipt = models.ImageField(upload_to='payment_receipts/', blank=True, null=True)
    payment_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="verified_orders"
    )

    def __str__(self) -> str:
        return f"Order {self.order_ref} - {self.get_status_display()}"

    def save(self, *args, **kwargs):
        """Automatically generate order_ref and claim_token on first save"""
        super().save(*args, **kwargs)
        if not self.order_ref:
            year = self.created_at.year
            self.order_ref = f"IMDC-{year}-{str(self.pk).zfill(5)}"
            self.claim_token = secrets.token_urlsafe(6)[:8].upper()
            super().save(update_fields=["order_ref", "claim_token"])

    @property
    def total_amount(self):
        """Calculate total amount for the order"""
        return sum((item.line_total for item in self.items.all()), Decimal("0.00"))


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="items"
    )
    product = models.ForeignKey(
        Product, on_delete=models.PROTECT, related_name="order_items"
    )
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self) -> str:
        return f"{self.product.name} × {self.quantity}"

    @property
    def line_total(self):
        return self.unit_price * self.quantity
