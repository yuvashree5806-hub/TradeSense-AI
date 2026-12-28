from rest_framework.decorators import api_view
from rest_framework.response import Response

from market_data.services import MarketDataError, quote_from_history

from .models import TradeRecord


def serialize_trade(record: TradeRecord) -> dict:
    live_price = None
    unrealized = None
    try:
        quote = quote_from_history(record.symbol)
        live_price = quote["price"]
        if record.status == "open" and record.action in {"BUY", "SELL"}:
            direction = 1 if record.action == "BUY" else -1
            unrealized = round((live_price - float(record.entry_price)) * direction, 4)
    except MarketDataError:
        pass

    exit_price = float(record.exit_price) if record.exit_price is not None else live_price
    return {
        "id": record.id,
        "symbol": record.symbol,
        "name": record.name,
        "action": record.action,
        "confidence": record.confidence,
        "composite_score": record.composite_score,
        "entry_price": float(record.entry_price),
        "exit_price": float(exit_price) if exit_price is not None else None,
        "quantity": float(record.quantity),
        "pnl": float(record.pnl) if record.pnl is not None else unrealized,
        "pnl_pct": record.pnl_pct,
        "explanation": record.explanation,
        "status": record.status,
        "created_at": record.created_at.isoformat(),
        "closed_at": record.closed_at.isoformat() if record.closed_at else None,
    }


@api_view(["GET"])
def history_view(request):
    qs = TradeRecord.objects.all()
    symbol = (request.query_params.get("symbol") or "").upper()
    if symbol:
        qs = qs.filter(symbol=symbol)
    records = [serialize_trade(item) for item in qs[:100]]
    closed = [r for r in records if r["pnl"] is not None and r["action"] != "STAY_OUT"]
    pnl_total = sum(r["pnl"] or 0 for r in closed)
    return Response(
        {
            "count": len(records),
            "realized_like_pnl": round(pnl_total, 2),
            "results": records,
        }
    )
