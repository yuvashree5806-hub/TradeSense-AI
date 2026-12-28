from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from market_data.services import MarketDataError

from .services import compute_factor_scores


@api_view(["GET"])
def scores_view(request):
    symbol = (request.query_params.get("symbol") or "").upper()
    period = request.query_params.get("period") or "6mo"
    if not symbol:
        return Response({"detail": "Query parameter 'symbol' is required."}, status=status.HTTP_400_BAD_REQUEST)
    try:
        return Response(compute_factor_scores(symbol, period=period))
    except MarketDataError as exc:
        return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
