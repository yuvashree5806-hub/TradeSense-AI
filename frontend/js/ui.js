(() => {
  const money = new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 2,
  });
  const compact = new Intl.NumberFormat("en-US", {
    notation: "compact",
    maximumFractionDigits: 2,
  });

  function formatMoney(value) {
    if (value === null || value === undefined || Number.isNaN(Number(value))) return "—";
    return money.format(Number(value));
  }

  function formatNumber(value, digits = 2) {
    if (value === null || value === undefined || Number.isNaN(Number(value))) return "—";
    return Number(value).toLocaleString("en-US", {
      minimumFractionDigits: digits,
      maximumFractionDigits: digits,
    });
  }

  function formatPct(value, digits = 2) {
    if (value === null || value === undefined || Number.isNaN(Number(value))) return "—";
    const sign = Number(value) > 0 ? "+" : "";
    return `${sign}${Number(value).toFixed(digits)}%`;
  }

  function signedClass(value) {
    const n = Number(value);
    if (n > 0) return "pos";
    if (n < 0) return "neg";
    return "muted";
  }

  function actionClass(action) {
    if (action === "BUY") return "badge-buy";
    if (action === "SELL") return "badge-sell";
    if (action === "STAY_OUT") return "badge-stay";
    return "badge-muted";
  }

  function setBusy(el, busy, label = "Loading live market data…") {
    if (!el) return;
    if (busy) {
      el.innerHTML = `<div class="state-block"><div class="spinner"></div><p>${label}</p></div>`;
    }
  }

  function showError(el, error, retryFn) {
    if (!el) return;
    const message = error?.message || "Unable to reach the TradeSense API.";
    el.innerHTML = `
      <div class="state-block error">
        <p class="state-title">Data request failed</p>
        <p>${message}</p>
        ${retryFn ? `<button class="btn btn-ghost" type="button" data-retry>Retry</button>` : ""}
      </div>`;
    const btn = el.querySelector("[data-retry]");
    if (btn && retryFn) btn.addEventListener("click", retryFn);
  }

  function optionList(select, stocks, selected) {
    select.innerHTML = stocks
      .map(
        (s) =>
          `<option value="${s.symbol}" ${s.symbol === selected ? "selected" : ""}>${s.symbol} — ${s.name}</option>`
      )
      .join("");
  }

  window.TSUI = {
    formatMoney,
    formatNumber,
    formatPct,
    formatCompact: (v) => (v == null ? "—" : compact.format(Number(v))),
    signedClass,
    actionClass,
    setBusy,
    showError,
    optionList,
  };
})();
