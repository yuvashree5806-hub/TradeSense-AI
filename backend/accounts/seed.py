from decimal import Decimal

from market_data.constants import STOCK_LOOKUP

from .models import Holding, PortfolioSettings

DEFAULT_HOLDINGS = [
    ("AAPL", "15", "178.40"),
    ("MSFT", "8", "392.10"),
    ("NVDA", "12", "118.55"),
    ("JPM", "10", "198.20"),
]


def ensure_portfolio():
    settings, _ = PortfolioSettings.objects.get_or_create(
        id=1,
        defaults={"cash_balance": Decimal("25000.00"), "risk_per_trade_pct": Decimal("1.00")},
    )
    if not Holding.objects.exists():
        for symbol, qty, cost in DEFAULT_HOLDINGS:
            info = STOCK_LOOKUP.get(symbol, {"name": symbol})
            Holding.objects.create(
                symbol=symbol,
                name=info["name"],
                quantity=Decimal(qty),
                avg_cost=Decimal(cost),
            )
    return settings
