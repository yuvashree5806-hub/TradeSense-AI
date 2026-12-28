from __future__ import annotations

from django.core.cache import cache

from indicators.services import compute_factor_scores
from market_data.constants import WATCHLIST


def decide_from_scores(scores: dict) -> dict:
    composite = scores["composite_score"]
    trend = next(f["score"] for f in scores["factors"] if f["key"] == "trend")
    momentum = next(f["score"] for f in scores["factors"] if f["key"] == "momentum")
    rsi = scores["metrics"]["rsi"]

    if composite >= 64 and trend >= 58 and rsi < 72:
        action = "BUY"
        thesis = (
            f"{scores['symbol']} screens constructive. Composite {composite:.1f}/100 with "
            f"aligned trend ({trend:.0f}) and usable momentum ({momentum:.0f}). "
            "A long bias is favored while price holds above the short-term average."
        )
    elif composite <= 38 and trend <= 42:
        action = "SELL"
        thesis = (
            f"{scores['symbol']} is structurally weak. Composite {composite:.1f}/100 and "
            f"trend {trend:.0f} argue for reducing exposure or looking for short setups."
        )
    else:
        action = "STAY_OUT"
        thesis = (
            f"{scores['symbol']} is mixed. Composite {composite:.1f}/100 does not clear a "
            "high-conviction threshold, so capital is better kept on the sidelines."
        )

    confidence = round(min(96, abs(composite - 50) * 1.7 + 28), 1)
    return {
        **scores,
        "action": action,
        "confidence": confidence,
        "explanation": thesis,
        "rules": {
            "buy": "Composite ≥ 64, trend ≥ 58, RSI below 72",
            "sell": "Composite ≤ 38 and trend ≤ 42",
            "stay_out": "All other regimes",
        },
    }


def generate_decision(symbol: str, persist: bool = True) -> dict:
    from trade_history.models import TradeRecord

    scores = compute_factor_scores(symbol)
    decision = decide_from_scores(scores)
    if persist:
        TradeRecord.objects.create(
            symbol=decision["symbol"],
            name=decision["name"],
            action=decision["action"],
            confidence=decision["confidence"],
            composite_score=decision["composite_score"],
            entry_price=decision["price"],
            explanation=decision["explanation"],
            status="open",
        )
    return decision


def watchlist_signals() -> list[dict]:
    cached = cache.get("watchlist_signals")
    if cached is not None:
        return cached
    results = []
    for item in WATCHLIST:
        try:
            results.append(generate_decision(item["symbol"], persist=False))
        except Exception as exc:  # noqa: BLE001
            results.append(
                {
                    "symbol": item["symbol"],
                    "name": item["name"],
                    "action": "UNAVAILABLE",
                    "error": str(exc),
                }
            )
    results.sort(key=lambda row: row.get("composite_score") or 0, reverse=True)
    cache.set("watchlist_signals", results, 180)
    return results
