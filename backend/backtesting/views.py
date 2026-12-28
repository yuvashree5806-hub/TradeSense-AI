from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from market_data.services import MarketDataError

from .services import run_backtest


@api_view(["GET"])
def backtest_view(request):
    symbol = (request.query_params.get("symbol") or "").upper()
    period = request.query_params.get("period") or "1y"
    if not symbol:
        return Response({"detail": "Query parameter 'symbol' is required."}, status=status.HTTP_400_BAD_REQUEST)
    try:
        capital = float(request.query_params.get("capital") or 10000)
    except ValueError:
        return Response({"detail": "capital must be a number."}, status=status.HTTP_400_BAD_REQUEST)
    try:
        return Response(run_backtest(symbol, period=period, initial_capital=capital))
    except MarketDataError as exc:
        return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
