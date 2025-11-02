from django.db import models
from django.conf import settings
from core.models import TimestampedModel
from catalog.models import Product


class Order(TimestampedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        PROCESSED = "processed", "Processed"
        CANCELLED = "cancelled", "Cancelled"

    class PaymentMethod(models.TextChoices):
        GCASH = "gcash", "GCash"
        PAYMAYA = "paymaya", "PayMaya"
        CARD = "card", "Credit/Debit Card"
        ONSITE = "onsite", "Pay Onsite"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.GCASH)
    transaction_id = models.CharField(max_length=64, blank=True)

    def __str__(self) -> str:
        return f"Order #{self.pk} - {self.get_status_display()}"

    @property
    def order_number(self):
        """Generate order number in format: IMDC-YYYY-XXXXX"""
        year = self.created_at.year
        # Format: IMDC-YYYY-XXXXX (using zero-padded ID)
        return f"IMDC-{year}-{str(self.pk).zfill(5)}"

    @property
    def total_amount(self):
        from decimal import Decimal
        return sum((item.line_total for item in self.items.all()), Decimal("0.00"))


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="order_items")
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self) -> str:
        return f"{self.product.name} × {self.quantity}"

    @property
    def line_total(self):
        return self.unit_price * self.quantity
