from decimal import Decimal

from rest_framework.decorators import api_view
from rest_framework.response import Response

from market_data.services import MarketDataError, quote_from_history

from .models import Holding
from .seed import ensure_portfolio


def serialize_portfolio():
    settings = ensure_portfolio()
    holdings = []
    invested = Decimal("0")
    market_value = Decimal("0")
    day_pnl = Decimal("0")

    for holding in Holding.objects.all():
        try:
            quote = quote_from_history(holding.symbol)
            price = Decimal(str(quote["price"]))
            change = Decimal(str(quote["change"]))
        except MarketDataError:
            quote = {"price": None, "change": None, "change_pct": None, "error": "unavailable"}
            price = holding.avg_cost
            change = Decimal("0")

        qty = holding.quantity
        value = (qty * price).quantize(Decimal("0.01"))
        cost = (qty * holding.avg_cost).quantize(Decimal("0.01"))
        pnl = value - cost
        invested += cost
        market_value += value
        day_pnl += (qty * change).quantize(Decimal("0.01"))
        holdings.append(
            {
                "symbol": holding.symbol,
                "name": holding.name,
                "quantity": float(qty),
                "avg_cost": float(holding.avg_cost),
                "price": float(price),
                "market_value": float(value),
                "cost_basis": float(cost),
                "unrealized_pnl": float(pnl),
                "unrealized_pnl_pct": float((pnl / cost * 100) if cost else 0),
                "day_pnl": float((qty * change).quantize(Decimal("0.01"))),
                "change_pct": quote.get("change_pct"),
            }
        )

    cash = settings.cash_balance
    total = cash + market_value
    return {
        "cash": float(cash),
        "invested": float(invested),
        "market_value": float(market_value),
        "total_value": float(total),
        "day_pnl": float(day_pnl),
        "unrealized_pnl": float(market_value - invested),
        "risk_per_trade_pct": float(settings.risk_per_trade_pct),
        "holdings": holdings,
    }


@api_view(["GET"])
def portfolio_view(request):
    return Response(serialize_portfolio())
