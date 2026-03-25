import pandas as pd
import numpy as np

def compute_analytics(prices):
    s = pd.Series(prices)

    # Moving averages
    ma20 = s.rolling(20).mean().iloc[-1]
    ma50 = s.rolling(50).mean().iloc[-1]

    # RSI (14-day)
    delta = s.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss
    rsi = (100 - 100 / (1 + rs)).iloc[-1]

    # Volatility
    daily_returns = s.pct_change().dropna()
    volatility = daily_returns.std() * np.sqrt(252) * 100

    # Trend
    trend = "bullish" if float(s.iloc[-1]) > float(ma20) else "bearish"

    return {
        "ma_20": round(float(ma20), 2),
        "ma_50": round(float(ma50), 2),
        "rsi": round(float(rsi), 2),
        "volatility_pct": round(float(volatility), 2),
        "trend": trend,
        "price_change_pct": round(
            ((float(s.iloc[-1]) - float(s.iloc[0])) / float(s.iloc[0])) * 100, 2
        )
    }