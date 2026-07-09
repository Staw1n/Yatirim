from core.config import ISKONTO_ORANI


def build_daily_summary(veriler):
    toplam = len(veriler)
    alim_bolgesinde = sum(1 for v in veriler if v.get("veri_var") and v.get("alim_bolgesinde"))
    beklemede = sum(1 for v in veriler if v.get("veri_var") and not v.get("alim_bolgesinde"))

    return {
        "toplam": toplam,
        "alim_bolgesinde": alim_bolgesinde,
        "beklemede": beklemede,
    }


def format_portfolio_summary(portfolio_positions):
    if not portfolio_positions:
        return "📦 Portföy: henüz pozisyon eklenmedi."

    lines = ["📦 Portföy:"]
    for kod, adet, maliyet, tarih in portfolio_positions:
        lines.append(f"- {kod}: {adet} adet @ {maliyet:.2f} TL")
    return "\n".join(lines)


def format_profit_summary(portfolio_positions, current_prices=None):
    if not portfolio_positions:
        return "📈 Portföy kâr/zarar: kayıtlı pozisyon yok."

    lines = ["📈 Portföy kâr/zarar:"]
    for kod, adet, maliyet, _ in portfolio_positions:
        price = current_prices.get(kod) if current_prices else maliyet
        current_value = float(adet) * float(price)
        cost_value = float(adet) * float(maliyet)
        pnl = current_value - cost_value
        lines.append(f"- {kod}: {pnl:+.2f} TL")
    return "\n".join(lines)


def analyze_portfolio(veriler, eski_durum=None):
    if eski_durum is None:
        eski_durum = {}

    notlar = [
        f"🆕 {v['kod']} yeni alım bölgesine girdi."
        for v in veriler
        if v.get("veri_var") and v.get("alim_bolgesinde") and not eski_durum.get(v["kod"], False)
    ]

    if not notlar:
        return "🛡️ Gözcü: İzlenen varlıklarda yeni bir durum değişikliği yok."

    return "🛡️ Gözcü:\n" + "\n".join(notlar)


def scan_opportunities(veriler):
    rapor = "🚀 *Fırsat Analizi*\n"
    basarili = sum(1 for v in veriler if v.get("veri_var"))

    for v in veriler:
        if not v.get("veri_var"):
            rapor += f"❌ {v['kod']}: Veri alınamadı.\n"
        elif v.get("alim_bolgesinde"):
            rapor += (
                f"✅ {v['kod']}: {v['guncel']:.2f} TL - ALIM BÖLGESİNDE "
                f"(referans: {v['referans']:.2f} TL)\n"
            )
        else:
            fark = ((v["guncel"] - v["hedef"]) / v["hedef"]) * 100
            rapor += (
                f"⏳ {v['kod']}: {v['guncel']:.2f} TL "
                f"(Hedef: {v['hedef']:.2f} TL / +%{fark:.1f})\n"
            )

    rapor += f"\n_Veri alınabilen varlık: {basarili}/{len(veriler)}_"
    return rapor


def rapor_olustur(veriler, tarih):
    mesaj = []

    mesaj.append(
        f"🤖 *Yatırım Takip Botu*\n"
        f"📅 {tarih.strftime('%d.%m.%Y %H:%M')}\n"
    )

    mesaj.append("")
    mesaj.append("🚀 *Fırsat Analizi*")

    for v in veriler:
        if not v["veri_var"]:
            mesaj.append(f"❌ {v['kod']} : Veri alınamadı.")
            continue

        if v["alim_bolgesinde"]:
            mesaj.append(
                f"✅ *{v['kod']}*\n"
                f"Fiyat : {v['guncel']:.2f}\n"
                f"Referans : {v['referans']:.2f}\n"
                f"🎯 ALIM BÖLGESİNDE"
            )
        else:
            fark = ((v["guncel"] - v["hedef"]) / v["hedef"]) * 100
            mesaj.append(
                f"⏳ *{v['kod']}*\n"
                f"Fiyat : {v['guncel']:.2f}\n"
                f"Hedef : {v['hedef']:.2f}\n"
                f"%{fark:.2f} yukarıda"
            )

        mesaj.append("")

    mesaj.append(
        f"_Referans fiyatın %{int(ISKONTO_ORANI * 100)} altı alım bölgesi olarak kabul edilir._"
    )

    return "\n".join(mesaj)