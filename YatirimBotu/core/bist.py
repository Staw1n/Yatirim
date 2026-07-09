import yfinance as yf

from core.config import (
    REFERANS_GUN,
    BIST_HISSELERI,
)

from core.logger import setup_logger

logger = setup_logger()


def hisse_gecmisi(hisse_kodu: str):
    """
    Yahoo Finance üzerinden son REFERANS_GUN günlük fiyat geçmişini döndürür.
    """

    try:
        ticker = yf.Ticker(f"{hisse_kodu}.IS")
        df = ticker.history(period=f"{REFERANS_GUN}d")

        if getattr(df, "empty", True):
            logger.warning(f"{hisse_kodu}: Veri bulunamadı.")
            return None

        return df

    except Exception as e:
        logger.error(f"{hisse_kodu}: {e}")
        return None


def hisse_fiyatlarini_getir(hisse_kodu: str = None):
    """
    İzlenen bütün hisselerin fiyat geçmişini döndürür.
    """
    if hisse_kodu is not None:
        return hisse_gecmisi(hisse_kodu)

    veriler = []

    for kod in BIST_HISSELERI:
        df = hisse_gecmisi(kod)

        if df is not None:
            veriler.append({
                "kod": kod,
                "tip": "HISSE",
                "veri": df,
            })

    return veriler