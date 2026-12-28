async function loadDashboard() {
  const root = document.getElementById("pageRoot");
  TSUI.setBusy(root, true, "Loading portfolio, market status and signals…");
  try {
    const data = await TSApi.getDashboard();
    renderDashboard(root, data);
  } catch (error) {
    TSUI.showError(root, error, loadDashboard);
  }
}

function renderDashboard(root, data) {
  const p = data.portfolio;
  const session = data.market.session;
  const indexes = data.market.indexes || {};
  root.innerHTML = `
    <section class="grid grid-4">
      ${kpi("Total equity", TSUI.formatMoney(p.total_value), `${TSUI.formatPct(p.day_pnl && p.total_value ? (p.day_pnl / p.total_value) * 100 : 0)} today`, p.day_pnl)}
      ${kpi("Day P/L", TSUI.formatMoney(p.day_pnl), "Mark-to-market vs prior close", p.day_pnl)}
      ${kpi("Cash", TSUI.formatMoney(p.cash), "Unallocated buying power")}
      ${kpi("Unrealized P/L", TSUI.formatMoney(p.unrealized_pnl), "Open holdings vs cost", p.unrealized_pnl)}
    </section>
    <section class="grid grid-2" style="margin-top:16px">
      <article class="card">
        <h3>Market status</h3>
        <p><span class="badge badge-live">${session.is_open ? "OPEN" : "CLOSED"}</span> ${session.label}</p>
        <p class="muted">${session.exchange} · ${session.local_time}</p>
        <div class="grid grid-2" style="margin-top:16px">
          ${indexCard(indexes.sp500)}
          ${indexCard(indexes.nasdaq)}
          ${indexCard(indexes.dow)}
          ${indexCard(indexes.vix)}
        </div>
      </article>
      <article class="card">
        <h3>Actionable signals</h3>
        ${(data.actionable_signals || []).length
          ? data.actionable_signals.map(signalRow).join("")
          : `<p class="muted">No BUY or SELL setups cleared the model threshold on the current watchlist.</p>`}
      </article>
    </section>
    <section class="grid grid-2" style="margin-top:16px">
      <article class="card">
        <h3>Holdings</h3>
        <div class="table-wrap">
          <table>
            <thead><tr><th>Symbol</th><th>Qty</th><th>Price</th><th>Value</th><th>P/L</th></tr></thead>
            <tbody>
              ${p.holdings
                .map(
                  (h) => `<tr>
                    <td><strong>${h.symbol}</strong></td>
                    <td>${TSUI.formatNumber(h.quantity, 2)}</td>
                    <td>${TSUI.formatMoney(h.price)}</td>
                    <td>${TSUI.formatMoney(h.market_value)}</td>
                    <td class="${TSUI.signedClass(h.unrealized_pnl)}">${TSUI.formatMoney(h.unrealized_pnl)} (${TSUI.formatPct(h.unrealized_pnl_pct)})</td>
                  </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>
      </article>
      <article class="card">
        <h3>Watchlist</h3>
        ${(data.watchlist || [])
          .map(
            (s) => `<div class="list-row">
              <div><strong>${s.symbol}</strong><div class="muted">${s.name}</div></div>
              <div class="right">
                <div>${s.price != null ? TSUI.formatMoney(s.price) : "—"}</div>
                <div class="${TSUI.signedClass(s.change_pct)}">${TSUI.formatPct(s.change_pct)}</div>
              </div>
            </div>`
          )
          .join("")}
      </article>
    </section>
  `;
}

function kpi(label, value, sub, signed) {
  const klass = signed === undefined ? "" : TSUI.signedClass(signed);
  return `<article class="card"><p class="kpi-label">${label}</p><p class="kpi-value ${klass}">${value}</p><p class="kpi-sub muted">${sub || ""}</p></article>`;
}

function indexCard(item) {
  if (!item) return "";
  return `<div class="card" style="padding:12px;box-shadow:none">
    <p class="kpi-label">${item.name}</p>
    <p class="kpi-value" style="font-size:20px">${item.price != null ? TSUI.formatNumber(item.price, 2) : "—"}</p>
    <p class="kpi-sub ${TSUI.signedClass(item.change_pct)}">${TSUI.formatPct(item.change_pct)}</p>
  </div>`;
}

function signalRow(s) {
  return `<div class="list-row">
    <div><strong>${s.symbol}</strong><div class="muted">Score ${TSUI.formatNumber(s.composite_score, 1)}</div></div>
    <span class="badge ${TSUI.actionClass(s.action)}">${s.action}</span>
  </div>`;
}

loadDashboard();
