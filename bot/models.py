from django.db import models


MESSAGE_CATEGORY = (
    ("CAN", "Cancellation"),
    ("BIL", "Billing"),
    ("REF", "Refund"),
    ("GEN", "General Query"),
    ("ACC", "Account Access")
)


class Trace(models.Model):
    user_message = models.CharField(max_length=500)
    bot_response = models.TextField(blank=True, null=True)
    category = models.CharField(choices=MESSAGE_CATEGORY, default='GEN')
    timestamp = models.DateTimeField(blank=True, null=True)
    response_time_ms = models.DecimalField(max_digits=7, decimal_places=3, default=9999.999)
