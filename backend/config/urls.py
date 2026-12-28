from pathlib import Path

from django.contrib import admin
from django.http import FileResponse, Http404
from django.urls import include, path, re_path
from django.views.static import serve

from config.settings import FRONTEND_DIR

PAGES = {
    "": "index.html",
    "index.html": "index.html",
    "analysis.html": "analysis.html",
    "decisions.html": "decisions.html",
    "backtesting.html": "backtesting.html",
    "risk.html": "risk.html",
    "history.html": "history.html",
}


def frontend_view(request, page=""):
    filename = PAGES.get(page, PAGES.get(page.strip("/")))
    if not filename:
        raise Http404("Unknown page")
    target = Path(FRONTEND_DIR) / filename
    if not target.exists():
        raise Http404("Frontend file missing")
    return FileResponse(open(target, "rb"), content_type="text/html")


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/portfolio/", include("accounts.urls")),
    path("api/market/", include("market_data.urls")),
    path("api/indicators/", include("indicators.urls")),
    path("api/trading/", include("trading_engine.urls")),
    path("api/risk/", include("risk_management.urls")),
    path("api/backtest/", include("backtesting.urls")),
    path("api/history/", include("trade_history.urls")),
    path("api/analytics/", include("analytics.urls")),
    re_path(r"^(?P<path>(?:css|js|assets)/.*)$", serve, {"document_root": FRONTEND_DIR}),
    path("", frontend_view, {"page": ""}),
    path("<str:page>", frontend_view),
]
