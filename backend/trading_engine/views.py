from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from market_data.services import MarketDataError

from .services import generate_decision, watchlist_signals


@api_view(["GET"])
def decision_view(request):
    symbol = (request.query_params.get("symbol") or "").upper()
    persist = request.query_params.get("persist", "1") != "0"
    if not symbol:
        return Response({"detail": "Query parameter 'symbol' is required."}, status=status.HTTP_400_BAD_REQUEST)
    try:
        return Response(generate_decision(symbol, persist=persist))
    except MarketDataError as exc:
        return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)


@api_view(["GET"])
def signals_view(request):
    return Response({"results": watchlist_signals()})
