import os
from dotenv import load_dotenv

# .env dosyasını yükle
load_dotenv()

# =========================
# TELEGRAM
# =========================
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# =========================
# GENEL AYARLAR
# =========================
REQUEST_TIMEOUT = 10

REFERANS_GUN = 30

ISKONTO_ORANI = 0.05

# =========================
# DOSYALAR
# =========================
DURUM_DOSYASI = "son_durum.json"

GECMIS_DOSYASI = "fiyat_gecmisi.csv"

DATABASE_FILE = "data/prices.db"

# =========================
# FONLAR
# =========================
FON_KODLARI = {
    "TTE": "YAT",
    "PPZ": "YAT",
}

# =========================
# HİSSELER
# =========================
BIST_HISSELERI = [
    "ISMEN",
    "RYGYO",
]