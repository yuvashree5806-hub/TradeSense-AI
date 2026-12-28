from django.urls import path

from .views import risk_plan_view

urlpatterns = [
    path("plan/", risk_plan_view, name="risk-plan"),
]
