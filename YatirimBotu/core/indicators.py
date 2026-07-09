import numpy as np
import pandas as pd


def calculate_indicators(series: pd.Series):
    series = pd.Series(series, dtype=float)
    if series.empty:
        return {}

    close = series.dropna()
    if close.empty:
        return {}

    sma20 = close.rolling(window=20, min_periods=1).mean().iloc[-1] if len(close) >= 1 else None
    sma50 = close.rolling(window=50, min_periods=1).mean().iloc[-1] if len(close) >= 1 else None
    sma200 = close.rolling(window=200, min_periods=1).mean().iloc[-1] if len(close) >= 1 else None

    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = (-delta).clip(lower=0)
    avg_gain = gain.rolling(window=14, min_periods=1).mean().iloc[-1] if len(gain) >= 1 else None
    avg_loss = loss.rolling(window=14, min_periods=1).mean().iloc[-1] if len(loss) >= 1 else None

    rsi = None
    if avg_gain is not None and avg_loss is not None:
        if avg_loss == 0:
            rsi = 100.0 if avg_gain > 0 else 50.0
        else:
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))

    ema12 = close.ewm(span=12, adjust=False).mean().iloc[-1] if len(close) >= 12 else None
    ema26 = close.ewm(span=26, adjust=False).mean().iloc[-1] if len(close) >= 26 else None
    macd = (ema12 - ema26) if ema12 is not None and ema26 is not None else None

    std = close.rolling(window=20, min_periods=1).std().iloc[-1] if len(close) >= 1 else None
    upper = sma20 + (2 * std) if sma20 is not None and std is not None else None
    lower = sma20 - (2 * std) if sma20 is not None and std is not None else None

    return {
        "sma20": sma20,
        "sma50": sma50,
        "sma200": sma200,
        "rsi14": rsi,
        "macd": macd,
        "bb_upper": upper,
        "bb_lower": lower,
    }
