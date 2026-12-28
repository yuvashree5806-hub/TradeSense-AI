from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .constants import WATCHLIST
from .services import MarketDataError, candles_payload, index_quotes, list_stocks, market_session, quote_from_history


@api_view(["GET"])
def stocks_view(request):
    detailed = request.query_params.get("detailed") == "1"
    if detailed:
        return Response({"results": list_stocks()})
    return Response({"results": WATCHLIST})


@api_view(["GET"])
def quote_view(request):
    symbol = (request.query_params.get("symbol") or "").upper()
    if not symbol:
        return Response({"detail": "Query parameter 'symbol' is required."}, status=status.HTTP_400_BAD_REQUEST)
    try:
        return Response(quote_from_history(symbol))
    except MarketDataError as exc:
        return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)


@api_view(["GET"])
def ohlcv_view(request):
    symbol = (request.query_params.get("symbol") or "").upper()
    period = request.query_params.get("period") or "6mo"
    if not symbol:
        return Response({"detail": "Query parameter 'symbol' is required."}, status=status.HTTP_400_BAD_REQUEST)
    try:
        return Response(candles_payload(symbol, period=period))
    except MarketDataError as exc:
        return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)


@api_view(["GET"])
def market_status_view(request):
    return Response({"session": market_session(), "indexes": index_quotes()})
