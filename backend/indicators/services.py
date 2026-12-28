from __future__ import annotations

import numpy as np
import pandas as pd

from market_data.constants import STOCK_LOOKUP
from market_data.services import MarketDataError, fetch_history


def _clamp(value: float, low: float = 0, high: float = 100) -> float:
    return float(max(low, min(high, value)))


def _rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = (-delta.clip(upper=0)).rolling(period).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def _atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    high = df["High"]
    low = df["Low"]
    close = df["Close"]
    prev_close = close.shift(1)
    tr = pd.concat(
        [(high - low), (high - prev_close).abs(), (low - prev_close).abs()],
        axis=1,
    ).max(axis=1)
    return tr.rolling(period).mean()


def compute_factor_scores(symbol: str, period: str = "6mo") -> dict:
    df = fetch_history(symbol, period=period)
    if len(df) < 60:
        raise MarketDataError(f"Not enough history to score {symbol}.")

    close = df["Close"]
    volume = df["Volume"].replace(0, np.nan)
    sma20 = close.rolling(20).mean()
    sma50 = close.rolling(50).mean()
    rsi = _rsi(close)
    atr = _atr(df)
    ret20 = close.pct_change(20)

    last_close = float(close.iloc[-1])
    last_sma20 = float(sma20.iloc[-1])
    last_sma50 = float(sma50.iloc[-1])
    last_rsi = float(rsi.iloc[-1]) if pd.notna(rsi.iloc[-1]) else 50
    last_atr = float(atr.iloc[-1]) if pd.notna(atr.iloc[-1]) else last_close * 0.02
    last_ret20 = float(ret20.iloc[-1]) if pd.notna(ret20.iloc[-1]) else 0
    vol_ratio = float((volume.iloc[-5:].mean() / volume.rolling(20).mean().iloc[-1])) if pd.notna(volume.rolling(20).mean().iloc[-1]) else 1

    trend = 50
    if last_close > last_sma20 > last_sma50:
        trend = 82 + min(18, (last_close / last_sma50 - 1) * 200)
    elif last_close > last_sma20:
        trend = 64
    elif last_close < last_sma20 < last_sma50:
        trend = 18
    else:
        trend = 38

    if last_rsi >= 70:
        momentum = 35
        momentum_note = "RSI is overbought; upside may be stretched."
    elif last_rsi <= 30:
        momentum = 32
        momentum_note = "RSI is oversold; bounce potential with elevated risk."
    else:
        momentum = _clamp(last_rsi)
        momentum_note = "RSI is in a tradable mid-range."

    atr_pct = last_atr / last_close * 100
    volatility = _clamp(100 - (atr_pct - 1.2) * 18)
    volume_score = _clamp(50 + (vol_ratio - 1) * 40)
    relative_strength = _clamp(50 + last_ret20 * 250)

    factors = [
        {
            "key": "trend",
            "name": "Trend",
            "score": round(_clamp(trend), 1),
            "detail": f"Price {last_close:.2f} vs SMA20 {last_sma20:.2f} / SMA50 {last_sma50:.2f}",
        },
        {
            "key": "momentum",
            "name": "Momentum",
            "score": round(_clamp(momentum), 1),
            "detail": f"RSI(14) {last_rsi:.1f}. {momentum_note}",
        },
        {
            "key": "volatility",
            "name": "Volatility Quality",
            "score": round(_clamp(volatility), 1),
            "detail": f"ATR is {atr_pct:.2f}% of price. Lower noise scores higher.",
        },
        {
            "key": "volume",
            "name": "Volume Confirmation",
            "score": round(_clamp(volume_score), 1),
            "detail": f"Recent volume is {vol_ratio:.2f}x the 20-day average.",
        },
        {
            "key": "relative_strength",
            "name": "Relative Strength",
            "score": round(_clamp(relative_strength), 1),
            "detail": f"20-day return {last_ret20 * 100:.2f}%.",
        },
    ]
    composite = round(sum(item["score"] for item in factors) / len(factors), 1)
    info = STOCK_LOOKUP.get(symbol.upper(), {"symbol": symbol.upper(), "name": symbol.upper(), "sector": "Unknown"})
    return {
        "symbol": info["symbol"],
        "name": info["name"],
        "sector": info.get("sector", "Unknown"),
        "price": round(last_close, 4),
        "composite_score": composite,
        "factors": factors,
        "metrics": {
            "rsi": round(last_rsi, 2),
            "sma20": round(last_sma20, 4),
            "sma50": round(last_sma50, 4),
            "atr": round(last_atr, 4),
            "atr_pct": round(atr_pct, 4),
            "return_20d_pct": round(last_ret20 * 100, 4),
        },
    }
