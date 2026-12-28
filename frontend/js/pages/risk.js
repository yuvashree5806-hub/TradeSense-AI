const symbolSelect = document.getElementById("symbolSelect");
const capitalInput = document.getElementById("capitalInput");
const riskInput = document.getElementById("riskInput");
const rrInput = document.getElementById("rrInput");
const runBtn = document.getElementById("runBtn");
const root = document.getElementById("riskRoot");

async function hydrate() {
  const [stocks, portfolio] = await Promise.all([TSApi.getStocks(false), TSApi.getPortfolio()]);
  TSUI.optionList(symbolSelect, stocks.results, TS_CONFIG.DEFAULT_SYMBOL);
  capitalInput.value = Math.round(portfolio.total_value);
  riskInput.value = portfolio.risk_per_trade_pct;
}

async function loadPlan() {
  TSUI.setBusy(root, true, "Building stop, target and position size…");
  try {
    const plan = await TSApi.getRiskPlan({
      symbol: symbolSelect.value,
      capital: capitalInput.value,
      risk_percent: riskInput.value,
      reward_ratio: rrInput.value,
    });
    root.innerHTML = `
      <div class="grid grid-4">
        ${metric("Action", `<span class="badge ${TSUI.actionClass(plan.action)}">${plan.action}</span>`)}
        ${metric("Last price", TSUI.formatMoney(plan.price))}
        ${metric("Stop-loss", TSUI.formatMoney(plan.stop_loss))}
        ${metric("Profit target", TSUI.formatMoney(plan.take_profit))}
      </div>
      <div class="grid grid-4" style="margin-top:16px">
        ${metric("Shares", plan.shares)}
        ${metric("Position value", TSUI.formatMoney(plan.position_value))}
        ${metric("Dollar risk", TSUI.formatMoney(plan.dollar_risk))}
        ${metric("Potential profit", TSUI.formatMoney(plan.potential_profit))}
      </div>
      <article class="card" style="margin-top:16px">
        <h3>Plan notes</h3>
        <p>${plan.explanation}</p>
        <p class="muted">ATR ${TSUI.formatNumber(plan.atr, 2)} · risk ${plan.risk_percent}% of ${TSUI.formatMoney(plan.capital)} · reward ${plan.reward_ratio}:1</p>
        <p>${plan.decision.explanation}</p>
      </article>
    `;
  } catch (error) {
    TSUI.showError(root, error, loadPlan);
  }
}

function metric(label, value) {
  return `<article class="card"><p class="kpi-label">${label}</p><p class="kpi-value" style="font-size:22px">${value}</p></article>`;
}

runBtn.addEventListener("click", loadPlan);
hydrate().then(loadPlan).catch((error) => TSUI.showError(root, error, hydrate));
