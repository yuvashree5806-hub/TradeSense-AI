const symbolSelect = document.getElementById("symbolSelect");
const runBtn = document.getElementById("runBtn");
const summary = document.getElementById("histSummary");
const tableRoot = document.getElementById("histTable");

async function hydrate() {
  const data = await TSApi.getStocks(false);
  symbolSelect.innerHTML = `<option value="">All symbols</option>` +
    data.results.map((s) => `<option value="${s.symbol}">${s.symbol}</option>`).join("");
}

async function loadHistory() {
  TSUI.setBusy(tableRoot, true, "Loading stored signals…");
  try {
    const data = await TSApi.getHistory(symbolSelect.value);
    summary.innerHTML = `
      ${card("Records", data.count)}
      ${card("Marked P/L", TSUI.formatMoney(data.realized_like_pnl), data.realized_like_pnl)}
    `;
    if (!data.results.length) {
      tableRoot.innerHTML = `<div class="state-block"><p>No stored signals yet. Generate a decision to persist history.</p></div>`;
      return;
    }
    tableRoot.innerHTML = `<div class="table-wrap"><table>
      <thead><tr><th>Time</th><th>Symbol</th><th>Action</th><th>Entry</th><th>Exit / live</th><th>P/L</th><th>Status</th></tr></thead>
      <tbody>
        ${data.results
          .map(
            (r) => `<tr>
              <td>${new Date(r.created_at).toLocaleString()}</td>
              <td><strong>${r.symbol}</strong></td>
              <td><span class="badge ${TSUI.actionClass(r.action)}">${r.action}</span></td>
              <td>${TSUI.formatMoney(r.entry_price)}</td>
              <td>${TSUI.formatMoney(r.exit_price)}</td>
              <td class="${TSUI.signedClass(r.pnl)}">${r.pnl == null ? "—" : TSUI.formatMoney(r.pnl)}</td>
              <td>${r.status}</td>
            </tr>`
          )
          .join("")}
      </tbody>
    </table></div>`;
  } catch (error) {
    TSUI.showError(tableRoot, error, loadHistory);
  }
}

function card(label, value, signed) {
  const klass = signed === undefined ? "" : TSUI.signedClass(signed);
  return `<article class="card"><p class="kpi-label">${label}</p><p class="kpi-value ${klass}">${value}</p></article>`;
}

runBtn.addEventListener("click", loadHistory);
hydrate().then(loadHistory).catch((error) => TSUI.showError(tableRoot, error, hydrate));
