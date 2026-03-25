let currentSymbol   = null;
let currentAnalytics = null;
let currentMeta     = null;
let priceChart      = null;

async function loadStock() {
  const raw = document.getElementById("ticker").value.trim();
  if (!raw) return;

  setLoading(true);

  const res  = await fetch(`/api/stock/${encodeURIComponent(raw)}`);
  const data = await res.json();

  setLoading(false);

  if (data.error) {
    showError(data.error);
    return;
  }

  currentSymbol   = data.symbol;
  currentAnalytics = data.analytics;
  currentMeta     = data;

  renderKPIs(data);
  renderChart(data.dates, data.closes, data);
  loadNews(data.symbol);
  loadHistory();

  document.getElementById("kpi-grid").style.display     = "grid";
  document.getElementById("chart-section").style.display = "block";
  document.getElementById("bottom-grid").style.display   = "grid";
  document.getElementById("ai-output").innerHTML         =
    "<em>Click 'Get AI Analysis' for AI-powered insights</em>";
  document.getElementById("error-box").style.display     = "none";
}

function renderKPIs(d) {
  const a  = d.analytics;
  const cs = d.currency_sym;

  document.getElementById("stock-header").innerHTML =
    `<span class="company-name">${d.display_name}</span>
     <span class="badge">${d.exchange}</span>
     <span class="badge sector">${d.sector}</span>`;

  document.getElementById("kpi-price").textContent    = cs + d.current_price;
  document.getElementById("kpi-mcap").textContent     = d.market_cap;
  document.getElementById("kpi-rsi").textContent      = a.rsi;
  document.getElementById("kpi-trend").textContent    = a.trend;
  document.getElementById("kpi-vol").textContent      = a.volatility_pct + "%";

  const chg   = a.price_change_pct;
  const chgEl = document.getElementById("kpi-chg");
  chgEl.textContent = (chg >= 0 ? "▲ +" : "▼ ") + chg + "%";
  chgEl.className   = "value " + (chg >= 0 ? "positive" : "negative");

  document.getElementById("kpi-ma20").textContent = cs + a.ma_20;
  document.getElementById("kpi-ma50").textContent = cs + a.ma_50;

  // RSI colour
  const rsiEl = document.getElementById("kpi-rsi");
  rsiEl.className = "value " +
    (a.rsi > 70 ? "negative" : a.rsi < 30 ? "positive" : "");
}

function renderChart(dates, closes, meta) {
  if (priceChart) priceChart.destroy();
  const ctx    = document.getElementById("priceChart").getContext("2d");
  const isUp   = closes[closes.length - 1] >= closes[0];
  const color  = isUp ? "#16a34a" : "#dc2626";

  document.getElementById("chart-title").textContent =
    `${meta.display_name} (${meta.symbol}) — 60-day price (${meta.currency})`;

  priceChart = new Chart(ctx, {
    type: "line",
    data: {
      labels: dates,
      datasets: [{
        label: meta.symbol,
        data: closes,
        borderColor: color,
        backgroundColor: color + "15",
        borderWidth: 2,
        pointRadius: 0,
        fill: true,
        tension: 0.3
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { maxTicksLimit: 8 } },
        y: { ticks: { callback: v => meta.currency_sym + v.toLocaleString() } }
      }
    }
  });
}

async function getAIAnalysis() {
  if (!currentSymbol) return;
  document.getElementById("ai-output").innerHTML =
    "<em>⏳ Analyzing with AI — please wait...</em>";

  const res  = await fetch("/api/analyze", {
    method:  "POST",
    headers: { "Content-Type": "application/json" },
    body:    JSON.stringify({
      symbol:        currentSymbol,
      analytics:     currentAnalytics,
      currency:      currentMeta.currency,
      currency_sym:  currentMeta.currency_sym,
      display_name:  currentMeta.display_name,
      exchange:      currentMeta.exchange,
      sector:        currentMeta.sector,
      market_cap:    currentMeta.market_cap,
      current_price: currentMeta.current_price,
      is_indian:     currentMeta.is_indian,
    })
  });

  const data = await res.json();
  if (data.error) {
    document.getElementById("ai-output").innerHTML =
      `<span style="color:red">Error: ${data.error}</span>`;
    return;
  }

  // Render markdown-style bold
  document.getElementById("ai-output").innerHTML =
    data.analysis
      .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
      .replace(/\n/g, "<br>");
}

async function loadNews(symbol) {
  const clean = symbol.replace(".NS","").replace(".BO","");
  const res   = await fetch(`/api/news/${clean}`);
  const data  = await res.json();
  document.getElementById("news-output").innerHTML =
    data.articles.length
      ? data.articles.map(a =>
          `<a href="${a.url}" target="_blank" class="news-item">
            <span class="news-meta">${a.source} · ${a.time}</span>
            <span class="news-title">${a.title}</span>
           </a>`
        ).join("")
      : "<em style='color:#94a3b8'>No recent news found.</em>";
}

async function loadHistory() {
  const res  = await fetch("/api/history");
  const data = await res.json();
  document.getElementById("history-output").innerHTML =
    data.history.map(h =>
      `<span class="history-tag"
         onclick="document.getElementById('ticker').value='${h.symbol}';loadStock()">
        ${h.symbol} <small>${h.count}</small>
       </span>`
    ).join("");
}

function setLoading(on) {
  document.querySelector(".search-bar button").textContent =
    on ? "Loading..." : "Analyze";
  document.querySelector(".search-bar button").disabled = on;
}

function showError(msg) {
  const el = document.getElementById("error-box");
  el.textContent     = "⚠ " + msg;
  el.style.display   = "block";
}

// Enter key support
document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("ticker").addEventListener("keydown", e => {
    if (e.key === "Enter") loadStock();
  });
  loadHistory();
});