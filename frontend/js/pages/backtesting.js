const symbolSelect = document.getElementById("symbolSelect");
const periodSelect = document.getElementById("periodSelect");
const capitalInput = document.getElementById("capitalInput");
const runBtn = document.getElementById("runBtn");
const kpis = document.getElementById("btKpis");
const chartBox = document.getElementById("equityChartWrap");
const logEl = document.getElementById("tradeLog");

async function hydrate() {
  const data = await TSApi.getStocks(false);
  TSUI.optionList(symbolSelect, data.results, TS_CONFIG.DEFAULT_SYMBOL);
  periodSelect.innerHTML = ["6mo", "1y", "2y", "5y"]
    .map((p) => `<option value="${p}" ${p === "1y" ? "selected" : ""}>${p}</option>`)
    .join("");
}

async function run() {
  TSUI.setBusy(kpis, true, "Running historical simulation…");
  TSUI.setBusy(chartBox, true);
  TSUI.setBusy(logEl, true);
  try {
    const data = await TSApi.getBacktest({
      symbol: symbolSelect.value,
      period: periodSelect.value,
      capital: capitalInput.value,
    });
    kpis.innerHTML = `
      ${card("Total return", TSUI.formatPct(data.total_return_pct), data.total_return_pct)}
      ${card("Win rate", TSUI.formatPct(data.win_rate), data.win_rate - 50)}
      ${card("Profit / loss", TSUI.formatMoney(data.profit_loss), data.profit_loss)}
      ${card("Max drawdown", TSUI.formatPct(data.max_drawdown_pct), -Math.abs(data.max_drawdown_pct))}
    `;
    chartBox.innerHTML = `<canvas id="equityChart"></canvas><p class="muted">${data.strategy}</p>`;
    TSCharts.lineChart("eq", document.getElementById("equityChart"), data.equity_curve, "#22c55e");
    logEl.innerHTML = `
      <div class="table-wrap"><table>
        <thead><tr><th>Entry</th><th>Exit</th><th>In</th><th>Out</th><th>P/L</th><th>Return</th></tr></thead>
        <tbody>
          ${data.trade_log
            .map(
              (t) => `<tr>
                <td>${t.entry_date}</td><td>${t.exit_date || "—"}</td>
                <td>${TSUI.formatMoney(t.entry_price)}</td>
                <td>${TSUI.formatMoney(t.exit_price)}</td>
                <td class="${TSUI.signedClass(t.pnl)}">${TSUI.formatMoney(t.pnl)}</td>
                <td class="${TSUI.signedClass(t.return_pct)}">${TSUI.formatPct(t.return_pct)}</td>
              </tr>`
            )
            .join("")}
        </tbody>
      </table></div>
      <p class="muted">${data.trades} closed trades · ${data.wins} wins · ${data.losses} losses · final ${TSUI.formatMoney(data.final_equity)}</p>
    `;
  } catch (error) {
    TSUI.showError(kpis, error, run);
    TSUI.showError(chartBox, error);
    TSUI.showError(logEl, error);
  }
}

function card(label, value, signed) {
  return `<article class="card"><p class="kpi-label">${label}</p><p class="kpi-value ${TSUI.signedClass(signed)}">${value}</p></article>`;
}

runBtn.addEventListener("click", run);
hydrate().then(run).catch((error) => TSUI.showError(kpis, error, hydrate));
