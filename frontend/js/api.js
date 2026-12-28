(() => {
  const { API_BASE, ENDPOINTS } = window.TS_CONFIG;

  function buildUrl(path, params = {}) {
    const url = new URL(path.replace(/^\//, ""), `${API_BASE}/`);
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== "") {
        url.searchParams.set(key, value);
      }
    });
    return url.toString();
  }

  async function request(path, params) {
    const response = await fetch(buildUrl(path, params), {
      headers: { Accept: "application/json" },
    });
    let payload = null;
    try {
      payload = await response.json();
    } catch {
      payload = null;
    }
    if (!response.ok) {
      const detail = payload?.detail || `Request failed (${response.status})`;
      const error = new Error(detail);
      error.status = response.status;
      error.payload = payload;
      throw error;
    }
    return payload;
  }

  window.TSApi = {
    endpoints: ENDPOINTS,
    getDashboard: () => request(ENDPOINTS.dashboard),
    getPortfolio: () => request(ENDPOINTS.portfolio),
    getStocks: (detailed = false) => request(ENDPOINTS.stocks, detailed ? { detailed: 1 } : {}),
    getQuote: (symbol) => request(ENDPOINTS.quote, { symbol }),
    getOhlcv: (symbol, period) => request(ENDPOINTS.ohlcv, { symbol, period }),
    getMarketStatus: () => request(ENDPOINTS.marketStatus),
    getScores: (symbol, period) => request(ENDPOINTS.scores, { symbol, period }),
    getDecision: (symbol, persist = true) =>
      request(ENDPOINTS.decision, { symbol, persist: persist ? 1 : 0 }),
    getSignals: () => request(ENDPOINTS.signals),
    getRiskPlan: (params) => request(ENDPOINTS.riskPlan, params),
    getBacktest: (params) => request(ENDPOINTS.backtest, params),
    getHistory: (symbol) => request(ENDPOINTS.history, { symbol }),
  };
})();
