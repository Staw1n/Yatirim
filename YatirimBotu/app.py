import subprocess
import sys
from flask import Flask, render_template_string, request, jsonify

from core.config import FON_KODLARI, BIST_HISSELERI
from core.storage import create_database, add_portfolio_position, add_alert, list_portfolio_positions
from core.report import build_daily_summary, scan_opportunities
from main import main as run_bot

app = Flask(__name__)

HTML = """
<!doctype html>
<html>
  <head>
    <title>Yatirim Asistanı</title>
    <style>
      body { font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }
      .card { border: 1px solid #ddd; border-radius: 10px; padding: 16px; margin-bottom: 16px; }
      button, input[type=submit] { padding: 8px 14px; margin-right: 8px; border: none; border-radius: 6px; background: #2563eb; color: white; cursor: pointer; }
      a { color: #2563eb; text-decoration: none; }
      input[type=text], input[type=number] { padding: 8px; margin-right: 8px; }
      #result-box { background: #f8fafc; }
    </style>
    <script>
      function setResult(message) {
        document.getElementById('result-text').innerText = message;
      }

      function runAction(url, label) {
        setResult(label + ' çalıştırılıyor...');
        fetch(url, {method: 'POST'})
          .then(r => r.json())
          .then(d => {
            if (d.report) {
              setResult(d.report.slice(0, 400));
            } else {
              setResult(d.message || JSON.stringify(d));
            }
          })
          .catch(err => setResult('Hata: ' + err.message));
      }

      function submitForm(form, url) {
        const formData = new FormData(form);
        setResult('Gönderiliyor...');
        fetch(url, {method: 'POST', body: formData})
          .then(r => r.json())
          .then(d => setResult(d.message || JSON.stringify(d)))
          .catch(err => setResult('Hata: ' + err.message));
      }
    </script>
  </head>
  <body>
    <h1>Yatirim Asistanı</h1>
    <p>Bu panel, botun güncel durumunu kısa bir bakışta görmenizi sağlar.</p>

    <div class="card">
      <h3>Hızlı İşlemler</h3>
      <button type="button" onclick="runAction('/run-report','Rapor Oluştur')">Rapor Oluştur</button>
      <button type="button" onclick="runAction('/health','Durum Kontrolü')">Durum Kontrolü</button>
    </div>

    <div class="card">
      <h3>Portföy Ekle</h3>
      <form onsubmit="event.preventDefault(); submitForm(this, '/portfolio');">
        <input type="text" name="kod" placeholder="Kod" required>
        <input type="number" step="0.01" name="adet" placeholder="Adet" required>
        <input type="number" step="0.01" name="maliyet" placeholder="Maliyet" required>
        <input type="submit" value="Ekle">
      </form>
    </div>

    <div class="card">
      <h3>Alarm Ekle</h3>
      <form onsubmit="event.preventDefault(); submitForm(this, '/alert');">
        <input type="text" name="kod" placeholder="Kod" required>
        <input type="text" name="tur" placeholder="tur" required>
        <input type="number" step="0.01" name="deger" placeholder="Değer" required>
        <input type="submit" value="Kaydet">
      </form>
    </div>

    <div class="card" id="result-box">
      <h3>Sonuç</h3>
      <p id="result-text">Hazır. Butona veya formu gönderdiğinde burada gerçek cevap görünür.</p>
    </div>

    <div class="card">
      <h3>Durum</h3>
      <ul>
        <li>Portföy durumu: Hazır</li>
        <li>Günlük rapor: Aktif</li>
        <li>Alarm ve sinyaller: Hazır</li>
      </ul>
    </div>

    <div class="card">
      <h3>Bağlantılar</h3>
      <p><a href="/health">Sağlık Kontrolü</a></p>
      <p><a href="/portfolio-list">Portföy Listesi</a></p>
    </div>
  </body>
</html>
"""


@app.route('/')
def index():
    return render_template_string(HTML)


@app.route('/health')
def health():
    return {"status": "ok", "assets": len(FON_KODLARI) + len(BIST_HISSELERI)}


@app.route('/run-report', methods=['POST'])
def run_report():
    create_database()
    report = run_bot()
    return jsonify({"status": "ok", "message": "Rapor üretildi ve gönderildi.", "report": report or ""})


@app.route('/portfolio', methods=['POST'])
def add_position():
    kod = request.form.get('kod', '').strip().upper()
    adet = float(request.form.get('adet', 0))
    maliyet = float(request.form.get('maliyet', 0))
    add_portfolio_position(kod, adet, maliyet)
    return jsonify({"status": "ok", "message": f"{kod} eklendi."})


@app.route('/alert', methods=['POST'])
def add_alert_route():
    kod = request.form.get('kod', '').strip().upper()
    tur = request.form.get('tur', '').strip()
    deger = float(request.form.get('deger', 0))
    add_alert(kod, tur, deger)
    return jsonify({"status": "ok", "message": f"Alarm kaydedildi: {kod}"})


@app.route('/portfolio-list')
def portfolio_list():
    positions = list_portfolio_positions()
    return jsonify({"positions": positions})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
