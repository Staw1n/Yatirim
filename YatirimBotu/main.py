from datetime import datetime

from core.logger import setup_logger
from core.config import FON_KODLARI, BIST_HISSELERI

from core.storage import (
    create_database,
    save_price_history,
    load_last_status,
    save_last_status,
    add_portfolio_position,
    list_portfolio_positions,
    add_alert,
)

from core.report import (
    analyze_portfolio,
    build_daily_summary,
    format_portfolio_summary,
    format_profit_summary,
    scan_opportunities,
)

from core.telegram import send_message, get_updates, reply_to_update
from core.tefas import fon_fiyatlarini_getir
from core.bist import hisse_fiyatlarini_getir
from core.analyzer import analiz_et
from core.portfolio import format_portfolio_value
from core.graphs import save_price_chart


logger = setup_logger()


def main():
    rapor = None

    try:

        logger.info("Bot başlatıldı.")

        create_database()

        sonuclar = []

        # -------------------------
        # TEFAS Fonları
        # -------------------------
        for kod, fon_tipi in FON_KODLARI.items():

            veri = fon_fiyatlarini_getir(kod, fon_tipi)

            sonuc = analiz_et(
                kod=kod,
                veri=veri,
                fiyat_kolonu="price"
            )

            sonuclar.append(sonuc)

        # -------------------------
        # BIST Hisseleri
        # -------------------------
        for kod in BIST_HISSELERI:

            veri = hisse_fiyatlarini_getir(kod)

            sonuc = analiz_et(
                kod=kod,
                veri=veri,
                fiyat_kolonu="Close"
            )

            sonuclar.append(sonuc)

        # -------------------------
        # Geçmiş fiyatları kaydet
        # -------------------------

        save_price_history(sonuclar)

        # -------------------------
        # Önceki durum
        # -------------------------

        eski_durum = load_last_status()

        # -------------------------
        # Rapor oluştur
        # -------------------------

        gozcu = analyze_portfolio(
            sonuclar,
            eski_durum
        )

        firsat = scan_opportunities(sonuclar)
        ozet = build_daily_summary(sonuclar)
        portfoy_positions = list_portfolio_positions()
        portfoy = format_portfolio_summary(portfoy_positions)
        kar_zarar = format_profit_summary(portfoy_positions, current_prices={kod: v.get('guncel') for kod, v in {item['kod']: item for item in sonuclar}.items() if isinstance(v, dict) and v.get('veri_var')})

        rapor = (
            f"🤖 *Yatırım Takip Botu*\n"
            f"{datetime.now():%d.%m.%Y %H:%M}\n\n"
            f"📊 Günlük Özet\n"
            f"Toplam izlenen varlık: {ozet['toplam']}\n"
            f"Alım bölgesinde: {ozet['alim_bolgesinde']}\n"
            f"Beklemede: {ozet['beklemede']}\n\n"
            f"{gozcu}\n\n"
            f"{portfoy}\n\n"
            f"{kar_zarar}\n\n"
            f"{format_portfolio_value()}\n\n"
            f"{firsat}"
        )

        print(rapor)

        # -------------------------
        # Telegram
        # -------------------------

        if send_message(rapor):
            logger.info("Telegram mesajı gönderildi.")
        else:
            logger.error("Telegram gönderilemedi.")

        # -------------------------
        # Son durum kaydı
        # -------------------------

        yeni_durum = {
            v["kod"]: v["alim_bolgesinde"]
            for v in sonuclar
            if v["veri_var"]
        }

        save_last_status(yeni_durum)

        logger.info("Bot başarıyla tamamlandı.")
        return rapor

    except Exception:

        logger.exception("Beklenmeyen hata oluştu.")

        send_message("❌ Yatırım Botu beklenmeyen bir hata ile durdu.")
        return None


def handle_telegram_commands():
    updates = get_updates()
    if not updates:
        return

    for update in updates:
        message = update.get("message", {})
        text = (message.get("text") or "").strip()
        if not text:
            continue

        if text == "/durum":
            reply_to_update(update, "Bot çalışıyor. Günlük rapor üretimi aktif.")
        elif text == "/portfoy":
            reply_to_update(update, format_portfolio_value())
        else:
            reply_to_update(update, "Kullanılabilir komutlar:\n/durum\n/portfoy")


if __name__ == "__main__":
    main()
    handle_telegram_commands()