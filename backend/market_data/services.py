from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import yfinance as yf
from django.core.cache import cache

from .constants import INDEXES, STOCK_LOOKUP, WATCHLIST

NY = ZoneInfo("America/New_York")


class MarketDataError(Exception):
    pass


def _flatten_columns(df: pd.DataFrame) -> pd.DataFrame:
    if isinstance(df.columns, pd.MultiIndex):
        df = df.copy()
        df.columns = [str(col[0]).title() if isinstance(col, tuple) else str(col) for col in df.columns]
    df.columns = [str(c).title() for c in df.columns]
    return df


def fetch_history(symbol: str, period: str = "6mo", interval: str = "1d") -> pd.DataFrame:
    cache_key = f"hist:{symbol}:{period}:{interval}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached.copy()

    try:
        df = yf.download(
            symbol,
            period=period,
            interval=interval,
            auto_adjust=True,
            progress=False,
            threads=False,
        )
    except Exception as exc:  # noqa: BLE001
        raise MarketDataError(f"Failed to download history for {symbol}: {exc}") from exc

    if df is None or df.empty:
        raise MarketDataError(f"No market history returned for {symbol}.")

    df = _flatten_columns(df)
    required = {"Open", "High", "Low", "Close"}
    missing = required - set(df.columns)
    if missing:
        raise MarketDataError(f"Incomplete OHLCV for {symbol}: missing {missing}")

    if "Volume" not in df.columns:
        df["Volume"] = 0

    df = df.dropna(subset=["Open", "High", "Low", "Close"])
    cache.set(cache_key, df, 180)
    return df.copy()


def candles_payload(symbol: str, period: str = "6mo") -> dict:
    df = fetch_history(symbol, period=period)
    candles = []
    for idx, row in df.iterrows():
        ts = idx.strftime("%Y-%m-%d") if hasattr(idx, "strftime") else str(idx)[:10]
        candles.append(
            {
                "time": ts,
                "open": round(float(row["Open"]), 4),
                "high": round(float(row["High"]), 4),
                "low": round(float(row["Low"]), 4),
                "close": round(float(row["Close"]), 4),
                "volume": int(row["Volume"]) if pd.notna(row["Volume"]) else 0,
            }
        )
    info = STOCK_LOOKUP.get(symbol.upper(), {"symbol": symbol.upper(), "name": symbol.upper(), "sector": "Unknown"})
    return {
        "symbol": info["symbol"],
        "name": info["name"],
        "sector": info["sector"],
        "period": period,
        "candles": candles,
    }


def quote_from_history(symbol: str) -> dict:
    df = fetch_history(symbol, period="6mo")
    last = df.iloc[-1]
    prev = df.iloc[-2] if len(df) > 1 else last
    price = float(last["Close"])
    previous = float(prev["Close"])
    change = price - previous
    change_pct = (change / previous * 100) if previous else 0
    info = STOCK_LOOKUP.get(symbol.upper(), {"symbol": symbol.upper(), "name": symbol.upper(), "sector": "Unknown"})
    return {
        "symbol": info["symbol"],
        "name": info["name"],
        "sector": info.get("sector", "Unknown"),
        "price": round(price, 4),
        "previous_close": round(previous, 4),
        "change": round(change, 4),
        "change_pct": round(change_pct, 4),
        "open": round(float(last["Open"]), 4),
        "high": round(float(last["High"]), 4),
        "low": round(float(last["Low"]), 4),
        "volume": int(last["Volume"]) if pd.notna(last["Volume"]) else 0,
        "as_of": last.name.strftime("%Y-%m-%d") if hasattr(last.name, "strftime") else str(last.name)[:10],
    }


def market_session() -> dict:
    now = datetime.now(NY)
    weekday = now.weekday() < 5
    open_time = now.replace(hour=9, minute=30, second=0, microsecond=0)
    close_time = now.replace(hour=16, minute=0, second=0, microsecond=0)
    is_open = weekday and open_time <= now <= close_time
    if not weekday:
        status = "closed_weekend"
        label = "Weekend — US cash session closed"
    elif now < open_time:
        status = "pre_market"
        label = "Pre-market"
    elif now > close_time:
        status = "after_hours"
        label = "After hours"
    else:
        status = "open"
        label = "Regular session"
    return {
        "status": status,
        "is_open": is_open,
        "label": label,
        "exchange": "NYSE / NASDAQ",
        "timezone": "America/New_York",
        "local_time": now.strftime("%Y-%m-%d %H:%M %Z"),
    }


def index_quotes() -> dict:
    payload = {}
    for item in INDEXES:
        try:
            payload[item["key"]] = {**quote_from_history(item["symbol"]), "name": item["name"]}
        except MarketDataError:
            payload[item["key"]] = {
                "symbol": item["symbol"],
                "name": item["name"],
                "price": None,
                "change": None,
                "change_pct": None,
                "error": "unavailable",
            }
    return payload


def list_stocks() -> list[dict]:
    stocks = []
    for item in WATCHLIST:
        try:
            stocks.append({**item, **{k: v for k, v in quote_from_history(item["symbol"]).items() if k not in item}})
        except MarketDataError:
            stocks.append({**item, "price": None, "change_pct": None, "error": "unavailable"})
    return stocks
