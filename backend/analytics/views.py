from rest_framework.decorators import api_view
from rest_framework.response import Response

from accounts.views import serialize_portfolio
from market_data.services import index_quotes, list_stocks, market_session
from trade_history.models import TradeRecord
from trade_history.views import serialize_trade
from trading_engine.services import watchlist_signals


@api_view(["GET"])
def dashboard_view(request):
    recent = [serialize_trade(item) for item in TradeRecord.objects.all()[:8]]
    signals = watchlist_signals()
    actionable = [s for s in signals if s.get("action") in {"BUY", "SELL"}]
    return Response(
        {
            "portfolio": serialize_portfolio(),
            "market": {"session": market_session(), "indexes": index_quotes()},
            "watchlist": list_stocks(),
            "signals": signals,
            "actionable_signals": actionable[:6],
            "recent_history": recent,
        }
    )
