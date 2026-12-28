from django.urls import path

from .views import decision_view, signals_view

urlpatterns = [
    path("decision/", decision_view, name="trading-decision"),
    path("signals/", signals_view, name="trading-signals"),
]
