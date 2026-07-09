from core.config import ISKONTO_ORANI
from core.indicators import calculate_indicators


def _moving_average(series, window):
    if len(series) < window:
        return None
    return float(series.tail(window).mean())


def _rsi(series, window=14):
    if len(series) < window + 1:
        return None

    delta = series.diff()
    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    avg_gain = gains.rolling(window=window).mean().iloc[-1]
    avg_loss = losses.rolling(window=window).mean().iloc[-1]

    if avg_loss == 0:
        return 100.0

    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def analiz_et(kod: str, veri, fiyat_kolonu: str):
    if veri is None or getattr(veri, "empty", True):
        return {
            "kod": kod,
            "veri_var": False,
        }

    try:
        guncel = float(veri[fiyat_kolonu].iloc[-1])
        referans = float(veri[fiyat_kolonu].max())
        hedef = referans * (1 - ISKONTO_ORANI)

        indicators = calculate_indicators(veri[fiyat_kolonu])

        return {
            "kod": kod,
            "veri_var": True,
            "guncel": guncel,
            "referans": referans,
            "hedef": hedef,
            "alim_bolgesinde": guncel <= hedef,
            "sma20": indicators.get("sma20"),
            "sma50": indicators.get("sma50"),
            "sma200": indicators.get("sma200"),
            "rsi14": indicators.get("rsi14"),
            "macd": indicators.get("macd"),
            "bb_upper": indicators.get("bb_upper"),
            "bb_lower": indicators.get("bb_lower"),
        }
    except Exception:
        return {
            "kod": kod,
            "veri_var": False,
        }


def analiz_yap(veriler):
    sonuclar = []

    for varlik in veriler:
        kod = varlik["kod"]
        tip = varlik["tip"]
        df = varlik["veri"]

        if tip == "FON":
            fiyat_kolonu = "price"
        else:
            fiyat_kolonu = "Close"

        sonuclar.append(analiz_et(kod=kod, veri=df, fiyat_kolonu=fiyat_kolonu))

    return sonuclar