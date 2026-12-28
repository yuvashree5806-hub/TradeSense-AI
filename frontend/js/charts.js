(() => {
  const instances = new Map();

  function destroy(key) {
    const chart = instances.get(key);
    if (!chart) return;
    if (typeof chart.remove === "function") chart.remove();
    if (typeof chart.destroy === "function") chart.destroy();
    instances.delete(key);
  }

  function candleChart(key, container, candles) {
    destroy(key);
    container.innerHTML = "";
    if (!window.LightweightCharts) {
      container.innerHTML = "<p class='muted'>Chart library failed to load.</p>";
      return;
    }
    const chart = LightweightCharts.createChart(container, {
      layout: {
        background: { color: "transparent" },
        textColor: "#94a3b8",
        fontFamily: "IBM Plex Sans, sans-serif",
      },
      grid: {
        vertLines: { color: "rgba(148,163,184,0.08)" },
        horzLines: { color: "rgba(148,163,184,0.08)" },
      },
      rightPriceScale: { borderColor: "rgba(148,163,184,0.15)" },
      timeScale: { borderColor: "rgba(148,163,184,0.15)" },
      crosshair: { mode: 1 },
    });
    const series = chart.addCandlestickSeries({
      upColor: "#22c55e",
      downColor: "#f43f5e",
      borderUpColor: "#22c55e",
      borderDownColor: "#f43f5e",
      wickUpColor: "#4ade80",
      wickDownColor: "#fb7185",
    });
    series.setData(candles.map((c) => ({ time: c.time, open: c.open, high: c.high, low: c.low, close: c.close })));
    chart.timeScale().fitContent();
    const observer = new ResizeObserver(() => chart.applyOptions({ width: container.clientWidth, height: container.clientHeight }));
    observer.observe(container);
    instances.set(key, chart);
  }

  function lineChart(key, canvas, points, color = "#3b82f6") {
    destroy(key);
    if (!window.Chart) return;
    const ctx = canvas.getContext("2d");
    const chart = new Chart(ctx, {
      type: "line",
      data: {
        labels: points.map((p) => p.time),
        datasets: [
          {
            data: points.map((p) => p.equity ?? p.value),
            borderColor: color,
            backgroundColor: "rgba(59,130,246,0.12)",
            fill: true,
            tension: 0.25,
            pointRadius: 0,
            borderWidth: 2,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          x: {
            ticks: { color: "#64748b", maxTicksLimit: 6 },
            grid: { color: "rgba(148,163,184,0.08)" },
          },
          y: {
            ticks: { color: "#64748b" },
            grid: { color: "rgba(148,163,184,0.08)" },
          },
        },
      },
    });
    instances.set(key, chart);
  }

  function radarChart(key, canvas, factors) {
    destroy(key);
    if (!window.Chart) return;
    const ctx = canvas.getContext("2d");
    const chart = new Chart(ctx, {
      type: "radar",
      data: {
        labels: factors.map((f) => f.name),
        datasets: [
          {
            data: factors.map((f) => f.score),
            borderColor: "#38bdf8",
            backgroundColor: "rgba(56,189,248,0.18)",
            pointBackgroundColor: "#22c55e",
            borderWidth: 2,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          r: {
            min: 0,
            max: 100,
            ticks: { display: false },
            grid: { color: "rgba(148,163,184,0.15)" },
            angleLines: { color: "rgba(148,163,184,0.15)" },
            pointLabels: { color: "#cbd5e1", font: { size: 11 } },
          },
        },
      },
    });
    instances.set(key, chart);
  }

  window.TSCharts = { candleChart, lineChart, radarChart, destroy };
})();
