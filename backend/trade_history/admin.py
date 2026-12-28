from django.contrib import admin

from .models import TradeRecord


@admin.register(TradeRecord)
class TradeRecordAdmin(admin.ModelAdmin):
    list_display = ("symbol", "action", "entry_price", "exit_price", "status", "created_at")
    list_filter = ("action", "status")
    search_fields = ("symbol",)
