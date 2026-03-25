# 📈 FinSight AI — Stock Market Intelligence Dashboard

> AI-powered stock analysis for Indian (NSE/BSE) and global markets (NYSE, NASDAQ)

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-3.x-lightgrey?logo=flask)
![Groq AI](https://img.shields.io/badge/AI-Groq%20LLaMA%203-orange)
![Markets](https://img.shields.io/badge/Markets-NSE%20%7C%20BSE%20%7C%20NYSE%20%7C%20NASDAQ-green)
![License](https://img.shields.io/badge/License-MIT-brightgreen)

---

## 🚀 What is FinSight AI?

FinSight AI is a full-stack web application that combines **real-time stock data**, **technical analytics**, **AI-powered market analysis**, and **financial news** into a single production-ready dashboard.

Built to showcase:
- 📊 **Data Analytics** — RSI, moving averages, volatility, trend detection (pandas + numpy)
- 🤖 **AI Integration** — Structured market assessments via Groq AI (LLaMA 3)
- 🔗 **API Orchestration** — Yahoo Finance + Groq + NewsAPI
- 🌐 **Web Development** — Responsive frontend with Chart.js (no frameworks)
- 🗄️ **Database** — SQLite search history and analytics

---

## ✨ Features

| Feature | Details |
|---|---|
| 🌍 Global Coverage | 150+ Indian stocks (NSE/BSE) + all US stocks auto-detected |
| 💱 Currency-Aware | INR (₹) for Indian stocks, USD ($) for US stocks |
| 📉 6 Technical Indicators | RSI, MA20, MA50, Volatility, Trend, 60d Change |
| 🤖 AI Analysis | Market assessment, risks, outlook, suggested action |
| 📰 Live News | Latest 6 headlines per stock via NewsAPI |
| 🔍 Search History | Most-searched tickers with click-to-search |
| ⚡ Quick Picks | One-click access to RELIANCE, TCS, AAPL, TSLA, NVDA |
| 📱 Responsive | Works on desktop and mobile |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│         Frontend (HTML + JS + Chart.js)      │
│  Search │ KPI Cards │ Chart │ AI │ News      │
└────────────────────┬────────────────────────┘
                     │ REST API
┌────────────────────▼────────────────────────┐
│           Backend (Python Flask)             │
│  /stock  /analyze  /news  /history  /suggest │
└──────┬──────────────┬──────────────┬─────────┘
       │              │              │
┌──────▼──────┐ ┌─────▼──────┐ ┌────▼──────┐
│ Yahoo Finance│ │  Groq AI   │ │  NewsAPI  │
│  (yfinance) │ │ LLaMA 3 8B │ │  Headlines│
└─────────────┘ └────────────┘ └───────────┘
                     │
         ┌───────────▼──────────┐
         │  pandas + numpy       │
         │  RSI · MA · Volatility│
         │  SQLite Search Log    │
         └──────────────────────┘
```

---

## 🛠️ Tech Stack

- **Backend:** Python 3.13, Flask
- **Data:** yfinance (Yahoo Finance), pandas, numpy
- **AI:** Groq SDK (LLaMA 3 8B — free tier)
- **News:** NewsAPI
- **Database:** SQLite (built-in Python)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript, Chart.js

---

## ⚡ Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/finsight-ai.git
cd finsight-ai
```

### 2. Install dependencies
```bash
pip install flask requests pandas numpy python-dotenv groq yfinance
```

### 3. Get free API keys

| Service | URL | Required |
|---|---|---|
| Groq AI | [console.groq.com](https://console.groq.com) | ✅ Free |
| NewsAPI | [newsapi.org](https://newsapi.org) | ✅ Free |
| Yahoo Finance | Built-in (no key) | — |

### 4. Create `.env` file
```env
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
NEWS_API_KEY=your_newsapi_key_here
```

### 5. Run
```bash
python app.py
```

Open **http://127.0.0.1:5000** 🎉

---

## 📖 How to Search

| You type | What you get |
|---|---|
| `RELIANCE` | Reliance Industries (NSE) in ₹ |
| `TCS` | Tata Consultancy Services in ₹ |
| `HDFCBANK` | HDFC Bank (NSE) in ₹ |
| `RELIANCE.NS` | Explicit NSE — same result |
| `HDFCBANK.BO` | HDFC Bank on BSE |
| `AAPL` | Apple Inc (NASDAQ) in $ |
| `TSLA` | Tesla Inc (NASDAQ) in $ |
| `^NSEI` | Nifty 50 Index |
| `^BSESN` | BSE Sensex |
| `^GSPC` | S&P 500 |

---

## 📁 Project Structure

```
finsight-ai/
├── app.py              ← Flask backend + all API routes
├── analytics.py        ← Technical indicator engine
├── requirements.txt    ← Python dependencies
├── .env                ← API keys (not committed)
├── .gitignore
├── static/
│   ├── style.css       ← Responsive UI
│   └── app.js          ← Frontend logic
└── templates/
    └── index.html      ← Dashboard page
```

---

## 📊 API Endpoints

```
GET  /api/stock/<symbol>   → Price data + analytics + company info
POST /api/analyze          → AI market analysis via Groq
GET  /api/news/<symbol>    → Latest 6 financial headlines
GET  /api/history          → Most searched tickers
GET  /api/search-suggest/<q> → Indian stock autocomplete
```

---

## 🔮 Roadmap

- [ ] Candlestick charts (OHLCV)
- [ ] Portfolio tracker with P&L
- [ ] Price alerts (email/browser)
- [ ] RSI backtesting module
- [ ] User authentication
- [ ] Docker + cloud deployment

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 🙏 Acknowledgements

- [yfinance](https://github.com/ranaroussi/yfinance) — Yahoo Finance data
- [Groq](https://groq.com) — Ultra-fast LLaMA 3 inference
- [Chart.js](https://chartjs.org) — Beautiful charts
- [NewsAPI](https://newsapi.org) — Financial headlines

---

*Built with Python, Flask, pandas, Groq AI — covering NSE · BSE · NYSE · NASDAQ*
