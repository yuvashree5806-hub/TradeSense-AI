const symbolSelect = document.getElementById("symbolSelect");
const periodSelect = document.getElementById("periodSelect");
const runBtn = document.getElementById("runBtn");
const chartEl = document.getElementById("candleChart");
const scoresEl = document.getElementById("scoresPanel");

async function hydrateSymbols() {
  const data = await TSApi.getStocks(false);
  TSUI.optionList(symbolSelect, data.results, TS_CONFIG.DEFAULT_SYMBOL);
  periodSelect.innerHTML = TS_CONFIG.PERIODS.map(
    (p) => `<option value="${p}" ${p === "6mo" ? "selected" : ""}>${p}</option>`
  ).join("");
}

async function loadAnalysis() {
  const symbol = symbolSelect.value || TS_CONFIG.DEFAULT_SYMBOL;
  const period = periodSelect.value || "6mo";
  TSUI.setBusy(chartEl, true, `Downloading ${symbol} candles…`);
  TSUI.setBusy(scoresEl, true, "Scoring five factors…");
  try {
    const [ohlcv, scores] = await Promise.all([
      TSApi.getOhlcv(symbol, period),
      TSApi.getScores(symbol, period),
    ]);
    chartEl.innerHTML = "";
    TSCharts.candleChart("ohlcv", chartEl, ohlcv.candles);
    scoresEl.innerHTML = `
      <div class="list-row">
        <div>
          <h3 style="margin:0">${scores.symbol} · ${scores.name}</h3>
          <p class="muted">${scores.sector} · Last ${TSUI.formatMoney(scores.price)}</p>
        </div>
        <div>
          <p class="kpi-label">Composite</p>
          <p class="kpi-value">${TSUI.formatNumber(scores.composite_score, 1)}</p>
        </div>
      </div>
      ${scores.factors
        .map(
          (f) => `<div class="factor">
            <strong>${f.name}</strong>
            <div class="bar"><span style="width:${f.score}%"></span></div>
            <span>${TSUI.formatNumber(f.score, 1)}</span>
            <p class="muted" style="grid-column:1 / -1;margin:0">${f.detail}</p>
          </div>`
        )
        .join("")}
      <canvas id="radar" height="240"></canvas>
    `;
    TSCharts.radarChart("radar", document.getElementById("radar"), scores.factors);
  } catch (error) {
    TSUI.showError(chartEl, error, loadAnalysis);
    TSUI.showError(scoresEl, error);
  }
}

runBtn.addEventListener("click", loadAnalysis);
hydrateSymbols()
  .then(loadAnalysis)
  .catch((error) => TSUI.showError(chartEl, error, hydrateSymbols));
