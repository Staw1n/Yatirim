from datetime import datetime, timedelta

from pytefas import Crawler

from core.config import (
    REFERANS_GUN,
    REQUEST_TIMEOUT,
    FON_KODLARI,
)

from core.logger import setup_logger

logger = setup_logger()


def fon_gecmisi(fon_kodu: str, fon_tipi: str):
    baslangic = datetime.now() - timedelta(days=REFERANS_GUN)
    bitis = datetime.now()

    try:
        crawler = Crawler(timeout=REQUEST_TIMEOUT)
        df = crawler.fetch(
            start=baslangic.strftime("%Y-%m-%d"),
            end=bitis.strftime("%Y-%m-%d"),
            kind=fon_tipi,
            fund_code=fon_kodu,
        )

        if df is None or getattr(df, "empty", True):
            logger.warning(f"{fon_kodu}: Veri bulunamadı.")
            return None

        return df.sort_values("date")

    except Exception as e:
        logger.error(f"{fon_kodu}: {e}")
        return None


def fon_fiyatlarini_getir(kod: str = None, fon_tipi: str = None):
    if kod is not None and fon_tipi is not None:
        return fon_gecmisi(kod, fon_tipi)

    veriler = []

    for kod, tip in FON_KODLARI.items():
        df = fon_gecmisi(kod, tip)

        if df is not None:
            veriler.append(
                {
                    "kod": kod,
                    "tip": "FON",
                    "veri": df,
                }
            )

    return veriler