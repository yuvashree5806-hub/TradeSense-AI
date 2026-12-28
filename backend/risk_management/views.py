from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from market_data.services import MarketDataError

from .services import build_risk_plan


@api_view(["GET"])
def risk_plan_view(request):
    symbol = (request.query_params.get("symbol") or "").upper()
    if not symbol:
        return Response({"detail": "Query parameter 'symbol' is required."}, status=status.HTTP_400_BAD_REQUEST)
    try:
        capital = float(request.query_params.get("capital") or 100000)
        risk_percent = float(request.query_params.get("risk_percent") or 1)
        reward_ratio = float(request.query_params.get("reward_ratio") or 2)
    except ValueError:
        return Response({"detail": "capital, risk_percent and reward_ratio must be numbers."}, status=status.HTTP_400_BAD_REQUEST)
    try:
        return Response(build_risk_plan(symbol, capital, risk_percent, reward_ratio))
    except MarketDataError as exc:
        return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
