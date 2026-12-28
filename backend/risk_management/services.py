from __future__ import annotations

from indicators.services import compute_factor_scores
from market_data.services import fetch_history
from trading_engine.services import decide_from_scores


def build_risk_plan(symbol: str, capital: float, risk_percent: float, reward_ratio: float = 2.0) -> dict:
    scores = compute_factor_scores(symbol)
    decision = decide_from_scores(scores)
    df = fetch_history(symbol, period="6mo")
    price = float(df["Close"].iloc[-1])
    atr = float(scores["metrics"]["atr"])

    action = decision["action"]
    if action == "SELL":
        stop_loss = round(price + atr * 1.4, 4)
        take_profit = round(price - atr * 1.4 * reward_ratio, 4)
        risk_per_share = abs(stop_loss - price)
    else:
        stop_loss = round(price - atr * 1.4, 4)
        take_profit = round(price + atr * 1.4 * reward_ratio, 4)
        risk_per_share = abs(price - stop_loss)

    risk_budget = capital * (risk_percent / 100)
    shares = int(risk_budget / risk_per_share) if risk_per_share else 0
    position_value = round(shares * price, 2)
    notional_risk = round(shares * risk_per_share, 2)
    reward_per_share = abs(take_profit - price)

    if action == "STAY_OUT":
        note = "Plan is hypothetical because the engine currently recommends staying out."
    elif action == "SELL":
        note = "Stops sit above price for a short / reduce plan. Size still uses the cash risk budget."
    else:
        note = "Long plan: invalidation is an ATR-based stop beneath the last close."

    return {
        "symbol": decision["symbol"],
        "name": decision["name"],
        "action": action,
        "price": round(price, 4),
        "capital": capital,
        "risk_percent": risk_percent,
        "reward_ratio": reward_ratio,
        "atr": round(atr, 4),
        "stop_loss": stop_loss,
        "take_profit": take_profit,
        "risk_per_share": round(risk_per_share, 4),
        "reward_per_share": round(reward_per_share, 4),
        "shares": shares,
        "position_value": position_value,
        "dollar_risk": notional_risk,
        "potential_profit": round(shares * reward_per_share, 2),
        "explanation": note,
        "decision": decision,
    }
