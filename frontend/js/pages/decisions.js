const symbolSelect = document.getElementById("symbolSelect");
const persistBox = document.getElementById("persistBox");
const runBtn = document.getElementById("runBtn");
const root = document.getElementById("decisionRoot");
const listRoot = document.getElementById("signalList");

async function hydrate() {
  const data = await TSApi.getStocks(false);
  TSUI.optionList(symbolSelect, data.results, TS_CONFIG.DEFAULT_SYMBOL);
}

async function loadDecision() {
  const symbol = symbolSelect.value || TS_CONFIG.DEFAULT_SYMBOL;
  TSUI.setBusy(root, true, `Evaluating ${symbol}…`);
  try {
    const d = await TSApi.getDecision(symbol, persistBox.checked);
    root.innerHTML = `
      <div class="decision-hero ${d.action}">
        <span class="badge ${TSUI.actionClass(d.action)}">${d.action.replace("_", " ")}</span>
        <h2 class="decision-action">${d.action.replace("_", " ")}</h2>
        <p>Confidence ${TSUI.formatNumber(d.confidence, 1)} · Composite ${TSUI.formatNumber(d.composite_score, 1)} · ${TSUI.formatMoney(d.price)}</p>
      </div>
      <p style="margin-top:16px;line-height:1.6">${d.explanation}</p>
      <div class="grid grid-3" style="margin-top:16px">
        ${d.factors
          .map(
            (f) => `<div class="card" style="box-shadow:none;padding:12px">
              <p class="kpi-label">${f.name}</p>
              <p class="kpi-value" style="font-size:22px">${TSUI.formatNumber(f.score, 1)}</p>
              <p class="muted">${f.detail}</p>
            </div>`
          )
          .join("")}
      </div>
      <p class="muted" style="margin-top:16px">Rules: ${d.rules.buy}. ${d.rules.sell}. Else stay out.</p>
    `;
  } catch (error) {
    TSUI.showError(root, error, loadDecision);
  }
}

async function loadSignals() {
  TSUI.setBusy(listRoot, true, "Scoring the full watchlist…");
  try {
    const data = await TSApi.getSignals();
    listRoot.innerHTML = data.results
      .map((s) => {
        if (s.error) {
          return `<div class="list-row"><div><strong>${s.symbol}</strong></div><span class="muted">${s.error}</span></div>`;
        }
        return `<div class="list-row">
          <div><strong>${s.symbol}</strong><div class="muted">${s.name} · ${TSUI.formatMoney(s.price)}</div></div>
          <div><span class="badge ${TSUI.actionClass(s.action)}">${s.action}</span></div>
        </div>`;
      })
      .join("");
  } catch (error) {
    TSUI.showError(listRoot, error, loadSignals);
  }
}

runBtn.addEventListener("click", loadDecision);
hydrate()
  .then(() => Promise.all([loadDecision(), loadSignals()]))
  .catch((error) => TSUI.showError(root, error, hydrate));
