from django.contrib import admin

from .models import Holding, PortfolioSettings


@admin.register(PortfolioSettings)
class PortfolioSettingsAdmin(admin.ModelAdmin):
    list_display = ("cash_balance", "risk_per_trade_pct", "updated_at")


@admin.register(Holding)
class HoldingAdmin(admin.ModelAdmin):
    list_display = ("symbol", "name", "quantity", "avg_cost")
