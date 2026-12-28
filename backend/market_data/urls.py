from django.urls import path

from .views import market_status_view, ohlcv_view, quote_view, stocks_view

urlpatterns = [
    path("stocks/", stocks_view, name="stocks"),
    path("quote/", quote_view, name="quote"),
    path("ohlcv/", ohlcv_view, name="ohlcv"),
    path("status/", market_status_view, name="market-status"),
]
