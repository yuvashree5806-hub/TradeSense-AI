from django.db import models


class TradeRecord(models.Model):
    ACTION_CHOICES = [
        ("BUY", "Buy"),
        ("SELL", "Sell"),
        ("STAY_OUT", "Stay out"),
    ]
    STATUS_CHOICES = [
        ("open", "Open"),
        ("closed", "Closed"),
    ]

    symbol = models.CharField(max_length=16)
    name = models.CharField(max_length=120, blank=True)
    action = models.CharField(max_length=16, choices=ACTION_CHOICES)
    confidence = models.FloatField()
    composite_score = models.FloatField()
    entry_price = models.DecimalField(max_digits=12, decimal_places=4)
    exit_price = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
    quantity = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    pnl = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    pnl_pct = models.FloatField(null=True, blank=True)
    explanation = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="open")
    created_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.symbol} {self.action} @ {self.entry_price}"
