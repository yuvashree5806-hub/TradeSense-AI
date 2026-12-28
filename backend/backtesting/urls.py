from django.urls import path

from .views import backtest_view

urlpatterns = [
    path("run/", backtest_view, name="backtest-run"),
]
