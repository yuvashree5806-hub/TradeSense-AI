(() => {
  const NAV = [
    { href: "/", file: "index.html", label: "Dashboard", caption: "Overview" },
    { href: "/analysis.html", file: "analysis.html", label: "Stock Analysis", caption: "Charts & scores" },
    { href: "/decisions.html", file: "decisions.html", label: "Trading Decisions", caption: "Buy / sell / wait" },
    { href: "/backtesting.html", file: "backtesting.html", label: "Backtesting", caption: "Historical edge" },
    { href: "/risk.html", file: "risk.html", label: "Risk Management", caption: "Stops & sizing" },
    { href: "/history.html", file: "history.html", label: "Trade History", caption: "Signals & P/L" },
  ];

  function currentFile() {
    const path = window.location.pathname;
    if (path === "/" || path.endsWith("/")) return "index.html";
    return path.split("/").pop();
  }

  function render() {
    const file = currentFile();
    const sidebar = document.getElementById("sidebar");
    if (!sidebar) return;
    sidebar.innerHTML = `
      <div class="brand">
        <div class="brand-mark">TS</div>
        <div>
          <p class="brand-name">TradeSense AI</p>
          <p class="brand-sub">Institutional desk</p>
        </div>
      </div>
      <nav class="nav">
        ${NAV.map((item) => {
          const active = file === item.file ? "active" : "";
          return `<a class="nav-link ${active}" href="${item.href}">
            <span class="nav-label">${item.label}</span>
            <span class="nav-caption">${item.caption}</span>
          </a>`;
        }).join("")}
      </nav>
      <div class="sidebar-foot">
        <p>Live Yahoo Finance feed via Django REST</p>
      </div>
    `;

    const toggle = document.getElementById("navToggle");
    toggle?.addEventListener("click", () => {
      document.body.classList.toggle("nav-open");
    });
  }

  render();
})();
