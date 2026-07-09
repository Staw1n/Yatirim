import sqlite3
from datetime import datetime

DB_NAME = "yatirim.db"


def create_database():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS fiyatlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tarih TEXT,
            kod TEXT,
            fiyat REAL,
            referans REAL,
            hedef REAL,
            alim INTEGER
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS durumlar (
            kod TEXT PRIMARY KEY,
            alim INTEGER,
            tarih TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS fiyat_gecmisi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tarih TEXT,
            kod TEXT,
            fiyat REAL,
            referans REAL,
            hedef REAL,
            alim INTEGER,
            sma20 REAL,
            rsi14 REAL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS portfoy (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kod TEXT,
            adet REAL,
            maliyet REAL,
            tarih TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS alarmlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kod TEXT,
            tur TEXT,
            deger REAL,
            aktif INTEGER,
            tarih TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_prices(veriler):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    tarih = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for v in veriler:
        if not v.get("veri_var"):
            continue

        cur.execute("""
            INSERT INTO fiyatlar
            (tarih,kod,fiyat,referans,hedef,alim)
            VALUES (?,?,?,?,?,?)
        """, (
            tarih,
            v["kod"],
            v["guncel"],
            v["referans"],
            v["hedef"],
            int(v["alim_bolgesinde"])
        ))

    conn.commit()
    conn.close()


def save_price_history(veriler):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    tarih = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for v in veriler:
        if not v.get("veri_var"):
            continue

        cur.execute("""
            INSERT INTO fiyat_gecmisi
            (tarih,kod,fiyat,referans,hedef,alim,sma20,rsi14)
            VALUES (?,?,?,?,?,?,?,?)
        """, (
            tarih,
            v["kod"],
            v.get("guncel"),
            v.get("referans"),
            v.get("hedef"),
            int(v.get("alim_bolgesinde", False)),
            v.get("sma20"),
            v.get("rsi14"),
        ))

    conn.commit()
    conn.close()


def save_last_status(durum):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    tarih = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for kod, alim in durum.items():
        cur.execute("""
            INSERT INTO durumlar (kod, alim, tarih)
            VALUES (?, ?, ?)
            ON CONFLICT(kod) DO UPDATE SET
                alim = excluded.alim,
                tarih = excluded.tarih
        """, (kod, int(bool(alim)), tarih))

    conn.commit()
    conn.close()


def load_last_status():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("SELECT kod, alim FROM durumlar")

    rows = cur.fetchall()
    conn.close()

    return {kod: bool(alim) for kod, alim in rows}


def add_portfolio_position(kod, adet, maliyet):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO portfoy (kod, adet, maliyet, tarih)
        VALUES (?, ?, ?, ?)
    """, (kod, float(adet), float(maliyet), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    conn.commit()
    conn.close()


def list_portfolio_positions():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT kod, adet, maliyet, tarih FROM portfoy ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows


def add_alert(kod, tur, deger, aktif=True):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO alarmlar (kod, tur, deger, aktif, tarih)
        VALUES (?, ?, ?, ?, ?)
    """, (kod, tur, float(deger), int(bool(aktif)), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    conn.commit()
    conn.close()