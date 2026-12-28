from django.db import models


class PortfolioSettings(models.Model):
    cash_balance = models.DecimalField(max_digits=14, decimal_places=2, default=25000)
    risk_per_trade_pct = models.DecimalField(max_digits=5, decimal_places=2, default=1.0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Portfolio settings"


class Holding(models.Model):
    symbol = models.CharField(max_length=16)
    name = models.CharField(max_length=120)
    quantity = models.DecimalField(max_digits=12, decimal_places=4)
    avg_cost = models.DecimalField(max_digits=12, decimal_places=4)

    class Meta:
        ordering = ["symbol"]

    def __str__(self) -> str:
        return f"{self.symbol} x {self.quantity}"
