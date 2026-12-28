window.TS_CONFIG = {
  API_BASE: `${window.location.origin}/api`,
  ENDPOINTS: {
    dashboard: "/analytics/dashboard/",
    portfolio: "/portfolio/",
    stocks: "/market/stocks/",
    quote: "/market/quote/",
    ohlcv: "/market/ohlcv/",
    marketStatus: "/market/status/",
    scores: "/indicators/scores/",
    decision: "/trading/decision/",
    signals: "/trading/signals/",
    riskPlan: "/risk/plan/",
    backtest: "/backtest/run/",
    history: "/history/",
  },
  DEFAULT_SYMBOL: "AAPL",
  PERIODS: ["1mo", "3mo", "6mo", "1y", "2y"],
};
