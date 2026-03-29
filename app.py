import os
import sqlite3
import requests
import yfinance as yf
from flask import Flask, render_template, jsonify, request
from dotenv import load_dotenv
from groq import Groq
from analytics import compute_analytics

load_dotenv()
app = Flask(__name__)
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ─── Indian stock universe (NSE) ────────────────────────────────────────────
INDIAN_STOCKS = {
    # Nifty 50
    "RELIANCE","TCS","HDFCBANK","ICICIBANK","INFY","HINDUNILVR","ITC",
    "SBIN","BHARTIARTL","KOTAKBANK","LT","AXISBANK","ASIANPAINT","MARUTI",
    "SUNPHARMA","TITAN","NESTLEIND","ULTRACEMCO","WIPRO","HCLTECH",
    "BAJFINANCE","BAJAJFINSV","TECHM","POWERGRID","NTPC","ONGC",
    "TATASTEEL","JSWSTEEL","ADANIENT","ADANIPORTS","TATAMOTORS","MM",
    "DRREDDY","CIPLA","DIVISLAB","BRITANNIA","GRASIM","HINDALCO",
    "COALINDIA","BPCL","EICHERMOT","HEROMOTOCO","APOLLOHOSP","TATACONSUM",
    "LTIM","PIDILITIND","SIEMENS","HAL","TATAPOWER","BAJAJ-AUTO",
    # Nifty Next 50
    "ADANIGREEN","ADANITRANS","AMBUJACEM","AUROPHARMA","BANDHANBNK",
    "BERGEPAINT","BIOCON","BOSCHLTD","CANBK","CHOLAFIN","COLPAL",
    "CONCOR","CUMMINSIND","DABUR","DLF","FEDERALBNK","GAIL","GODREJCP",
    "GODREJPROP","HAVELLS","ICICIGI","ICICIPRULI","IDFCFIRSTB","INDIGO",
    "INDUSTOWER","LUPIN","MARICO","MCDOWELL-N","MFSL","MOTHERSON",
    "MPHASIS","MRF","NAUKRI","NMDC","OFSS","PEL","PETRONET","PFC",
    "PHOENIXLTD","PIIND","RECLTD","SAIL","SHREECEM","SOLARINDS",
    "SUNTV","TORNTPHARM","TORNTPOWER","TRENT","UBL","VEDL","VOLTAS",
    # Popular mid/small cap
    "ZOMATO","PAYTM","NYKAA","POLICYBZR","DELHIVERY","IRCTC","IRFC",
    "RVNL","RAILVIKAS","HUDCO","SJVN","NHPC","BHEL","BEL","BEML",
    "MTNL","NBCC","NLCINDIA","COCHINSHIP","MAZAGON","GRSE","MIDHANI",
    "HFCL","TEJASNET","STERLITE","RPOWER","SUZLON","INOXWIND","RITES",
    "TITAGARH","TEXRAIL","KPITTECH","LTTS","PERSISTENT","COFORGE",
    "HAPPSTMNDS","ZENSAR","MASTEK","TANLA","ROUTE","INDIAMART",
    "JUSTDIAL","MATRIMONY","CARTRADE","EASEMYTRIP","RATEGAIN",
    "AAVAS","HOMEFIRST","APTUS","CREDITACC","SPANDANA","UJJIVANSFB",
    "EQUITASBNK","SURYODAY","ESAFSFB","UTKARSHBNK","JKBANK","DCBBANK",
    "KARURVSYA","CITYUNIONB","SOUTHBANK","TMB","CSBBANK",
    # PSU Banks
    "PNB","BANKBARODA","UNIONBANK","CANARABANK","INDIANB","MAHABANK",
    "UCOBANK","CENTRALBK","IOB","PSB",
    # Insurance
    "LICI","SBILIFE","HDFCLIFE","MAXFINSERV","STARHEALTH","NIACL",
    # Pharma
    "ALKEM","IPCALAB","NATCOPHARM","GRANULES","LAURUSLABS","SUNPHARMA",
    "GLENMARK","MANKIND","JBCHEPHARM","ERIS","AJANTPHARM","SEQUENT",
    # Auto
    "ASHOKLEY","TVSMOTOR","BALKRISIND","APOLLOTYRE","CEATLTD","BHARATFORG",
    "ENDURANCE","MOTHERSON","SCHAEFFLER","TIINDIA","SUNDRMFAST",
    # Real estate
    "PRESTIGE","BRIGADE","SOBHA","MAHLIFE","GODREJPROP","OBEROIRLTY",
    "PHOENIXLTD","SUNTECK","KOLTEPATIL","PURVA",
}

# ─── DB setup ────────────────────────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect("finsight.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS searches (
            id        INTEGER PRIMARY KEY,
            symbol    TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ─── Symbol resolution ───────────────────────────────────────────────────────
def resolve_symbol(raw: str):
    """
    Returns (yf_symbol, is_indian) tuple.
    Handles:
      - Plain Indian names  → append .NS
      - Already suffixed    → pass through
      - Indices (^NSEI etc) → pass through
      - US / global tickers → pass through
    """
    s = raw.upper().strip()

    # Already has suffix or is an index
    if "." in s or s.startswith("^"):
        is_indian = s.endswith(".NS") or s.endswith(".BO") or s in ("^NSEI","^BSESN","^NSMIDCP")
        return s, is_indian

    # Known Indian stock
    if s in INDIAN_STOCKS:
        return s + ".NS", True

    # Try .NS first, then .BO, then assume US
    for suffix, indian in [(".NS", True), (".BO", True), ("", False)]:
        sym = s + suffix
        try:
            t    = yf.Ticker(sym)
            hist = t.history(period="5d")
            if not hist.empty:
                return sym, indian
        except Exception:
            continue

    return s, False   # fallback — let yfinance handle the error


# ─── Routes ──────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/stock/<symbol>")
def get_stock(symbol):
    try:
        yf_symbol, is_indian = resolve_symbol(symbol)
        ticker = yf.Ticker(yf_symbol)
        hist   = ticker.history(period="3mo")

        if hist.empty:
            return jsonify({
                "error": f"No data found for '{symbol}'. "
                         "For Indian stocks try RELIANCE.NS or TCS.NS, "
                         "for US stocks try AAPL or TSLA."
            }), 404

        dates  = [str(d.date()) for d in hist.index]
        closes = [round(float(c), 2) for c in hist["Close"].tolist()]

        info         = ticker.info
        company_name = info.get("longName") or info.get("shortName") or symbol.upper()
        currency     = info.get("currency", "INR" if is_indian else "USD")
        currency_sym = "₹" if currency == "INR" else ("$" if currency == "USD" else currency)
        exchange     = info.get("exchange", "NSE" if is_indian else "NASDAQ")
        sector       = info.get("sector", "—")
        market_cap   = info.get("marketCap")

        if market_cap:
            if currency == "INR":
                if market_cap >= 1e12:
                    mc_str = f"₹{market_cap/1e12:.2f}T"
                elif market_cap >= 1e9:
                    mc_str = f"₹{market_cap/1e9:.2f}B"
                else:
                    mc_str = f"₹{market_cap/1e7:.2f}Cr"
            else:
                mc_str = f"${market_cap/1e9:.2f}B"
        else:
            mc_str = "—"

        analytics = compute_analytics(closes)

        # Log search
        conn = sqlite3.connect("finsight.db")
        conn.execute("INSERT INTO searches (symbol) VALUES (?)", (symbol.upper(),))
        conn.commit()
        conn.close()

        return jsonify({
            "symbol":       symbol.upper(),
            "yf_symbol":    yf_symbol,
            "display_name": company_name,
            "currency":     currency,
            "currency_sym": currency_sym,
            "exchange":     exchange,
            "sector":       sector,
            "market_cap":   mc_str,
            "is_indian":    is_indian,
            "dates":        dates,
            "closes":       closes,
            "analytics":    analytics,
            "current_price": closes[-1] if closes else None,
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/analyze", methods=["POST"])
def analyze():
    try:
        body         = request.json
        symbol       = body.get("symbol", "")
        stats        = body.get("analytics", {})
        currency     = body.get("currency", "USD")
        currency_sym = body.get("currency_sym", "$")
        company_name = body.get("display_name", symbol)
        exchange     = body.get("exchange", "")
        sector       = body.get("sector", "")
        market_cap   = body.get("market_cap", "—")
        current_price= body.get("current_price", "—")
        is_indian    = body.get("is_indian", False)

        market_context = "Indian stock market (NSE/BSE)" if is_indian else "global stock market"

        prompt = f"""You are an expert financial analyst specializing in the {market_context}.

Company: {company_name} ({symbol})
Exchange: {exchange} | Sector: {sector}
Market Cap: {market_cap} | Current Price: {currency_sym}{current_price}
Currency: {currency}

Technical indicators:
- RSI (14-day): {stats.get('rsi', '—')} {'[Overbought >70]' if float(stats.get('rsi',50)) > 70 else '[Oversold <30]' if float(stats.get('rsi',50)) < 30 else '[Neutral 30-70]'}
- 20-day MA: {currency_sym}{stats.get('ma_20', '—')}
- 50-day MA: {currency_sym}{stats.get('ma_50', '—')}
- Price vs MA20: {'Above (bullish)' if stats.get('trend') == 'bullish' else 'Below (bearish)'}
- Annualised Volatility: {stats.get('volatility_pct', '—')}%
- 60-day price change: {stats.get('price_change_pct', '—')}%

Please provide a structured analysis:

**1. Market Assessment**
Brief overview of the stock's current position (2-3 sentences).

**2. Technical Analysis**
Interpret the RSI, moving averages, and volatility in plain language.

**3. Key Risk Factors**
2-3 specific risks relevant to this company/sector.

**4. Short-term Outlook (1-4 weeks)**
Bullish / Bearish / Neutral — with clear reasoning.

**5. Suggested Action**
Buy / Hold / Watch / Avoid — with a brief rationale. (This is not financial advice.)

Keep the tone professional and concise."""

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=700,
            temperature=0.4,
        )

        analysis_text = response.choices[0].message.content
        return jsonify({"analysis": analysis_text})

    except Exception as e:
        return jsonify({"error": f"AI analysis failed: {str(e)}"}), 500


@app.route("/api/news/<symbol>")
def get_news(symbol):
    try:
        news_key = os.getenv("NEWS_API_KEY")
        # Use company-friendly search term
        query = symbol.replace(".NS","").replace(".BO","")
        url   = (f"https://newsapi.org/v2/everything"
                 f"?q={query}+stock&sortBy=publishedAt"
                 f"&language=en&pageSize=6&apikey={news_key}")
        data  = requests.get(url, timeout=8).json()

        articles = [
            {
                "title":  a["title"],
                "url":    a["url"],
                "source": a["source"]["name"],
                "time":   a.get("publishedAt","")[:10]
            }
            for a in data.get("articles", [])
            if a.get("title") and "[Removed]" not in a.get("title","")
        ]
        return jsonify({"articles": articles})

    except Exception as e:
        return jsonify({"articles": [], "error": str(e)})


@app.route("/api/history")
def get_history():
    try:
        conn = sqlite3.connect("finsight.db")
        rows = conn.execute(
            """SELECT symbol, COUNT(*) as cnt
               FROM searches
               GROUP BY symbol
               ORDER BY cnt DESC
               LIMIT 12"""
        ).fetchall()
        conn.close()
        return jsonify({"history": [{"symbol": r[0], "count": r[1]} for r in rows]})
    except Exception as e:
        return jsonify({"history": [], "error": str(e)})


@app.route("/api/search-suggest/<query>")
def search_suggest(query):
    """Returns matching Indian + US tickers for autocomplete."""
    q = query.upper()
    indian_matches = [s for s in INDIAN_STOCKS if s.startswith(q)][:6]
    return jsonify({"suggestions": indian_matches})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)