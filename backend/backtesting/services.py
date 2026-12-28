from __future__ import annotations

import numpy as np

from indicators.services import _rsi
from market_data.constants import STOCK_LOOKUP
from market_data.services import MarketDataError, fetch_history


def run_backtest(symbol: str, period: str = "1y", initial_capital: float = 10000.0) -> dict:
    df = fetch_history(symbol, period=period)
    if len(df) < 80:
        raise MarketDataError(f"Not enough history to backtest {symbol}.")

    close = df["Close"]
    sma20 = close.rolling(20).mean()
    sma50 = close.rolling(50).mean()
    rsi = _rsi(close)

    cash = initial_capital
    shares = 0
    entry = 0.0
    equity_curve = []
    trades = []
    peak = initial_capital
    max_dd = 0.0

    for i in range(50, len(df)):
        price = float(close.iloc[i])
        long_signal = sma20.iloc[i] > sma50.iloc[i] and 45 <= float(rsi.iloc[i]) <= 68
        exit_signal = sma20.iloc[i] < sma50.iloc[i] or float(rsi.iloc[i]) >= 74

        ts = df.index[i]
        date = ts.strftime("%Y-%m-%d") if hasattr(ts, "strftime") else str(ts)[:10]

        if shares == 0 and long_signal:
            shares = int(cash // price)
            if shares > 0:
                cash -= shares * price
                entry = price
                trades.append(
                    {
                        "entry_date": date,
                        "entry_price": round(entry, 4),
                        "exit_date": None,
                        "exit_price": None,
                        "pnl": None,
                        "return_pct": None,
                        "status": "open",
                    }
                )
        elif shares > 0 and exit_signal:
            cash += shares * price
            pnl = (price - entry) * shares
            ret = (price / entry - 1) * 100
            trades[-1].update(
                {
                    "exit_date": date,
                    "exit_price": round(price, 4),
                    "pnl": round(pnl, 2),
                    "return_pct": round(ret, 2),
                    "status": "closed",
                }
            )
            shares = 0
            entry = 0.0

        equity = cash + shares * price
        peak = max(peak, equity)
        drawdown = (equity - peak) / peak if peak else 0
        max_dd = min(max_dd, drawdown)
        equity_curve.append({"time": date, "equity": round(equity, 2)})

    if shares > 0:
        price = float(close.iloc[-1])
        cash += shares * price
        pnl = (price - entry) * shares
        trades[-1].update(
            {
                "exit_date": equity_curve[-1]["time"],
                "exit_price": round(price, 4),
                "pnl": round(pnl, 2),
                "return_pct": round((price / entry - 1) * 100, 2),
                "status": "closed",
            }
        )
        shares = 0

    closed = [t for t in trades if t["status"] == "closed" and t["pnl"] is not None]
    wins = [t for t in closed if t["pnl"] > 0]
    losses = [t for t in closed if t["pnl"] <= 0]
    total_pnl = sum(t["pnl"] for t in closed)
    final_equity = cash
    total_return = (final_equity / initial_capital - 1) * 100
    info = STOCK_LOOKUP.get(symbol.upper(), {"symbol": symbol.upper(), "name": symbol.upper()})

    return {
        "symbol": info["symbol"],
        "name": info.get("name", symbol.upper()),
        "period": period,
        "strategy": "Long when SMA20 > SMA50 and RSI is 45–68. Exit when SMA20 < SMA50 or RSI ≥ 74.",
        "initial_capital": initial_capital,
        "final_equity": round(final_equity, 2),
        "total_return_pct": round(total_return, 2),
        "profit_loss": round(total_pnl, 2),
        "trades": len(closed),
        "wins": len(wins),
        "losses": len(losses),
        "win_rate": round((len(wins) / len(closed) * 100) if closed else 0, 2),
        "max_drawdown_pct": round(max_dd * 100, 2),
        "avg_win": round(float(np.mean([t["pnl"] for t in wins])) if wins else 0, 2),
        "avg_loss": round(float(np.mean([t["pnl"] for t in losses])) if losses else 0, 2),
        "equity_curve": equity_curve,
        "trade_log": closed[-25:],
    }
