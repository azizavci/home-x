# Home-X v1.0.0 — Akıllı Ev Sensör Paneli

Arduino veya ESP32'den sıcaklık & nem verisi okuyup canlı bir React panosunda görüntüleyen tam yığın IoT izleme sistemi.

---

## Özellikler

- Canlı sıcaklık & nem okumaları (1 saniyelik güncelleme)
- Geçmiş çizgi grafiği ve istatistikler
- SQLite (varsayılan) veya MongoDB desteği
- Docker ile tek komutta çalıştırma

---

## Mimari

```
Arduino / ESP32  →  ArduinoReader  →  SensorService  →  Repository  →  Flask API  →  React
```

| Katman | Konum |
|---|---|
| API | `backend/api/` |
| İş Mantığı | `backend/service/` |
| Veritabanı | `backend/repository/` |
| Arayüz | `frontend/src/` |

---

## API Endpoint'leri

| Endpoint | Açıklama |
|---|---|
| `GET /api/son` | En son okuma |
| `GET /api/veriler?limit=N` | Son N okuma |
| `GET /api/istatistik` | Ortalama / min / max |
| `GET /api/durum` | Arduino bağlantı durumu |

---

## Başlarken

### Yerel Geliştirme

```bash
# Backend
cd backend && pip install -r requirements.txt && python app.py

# Frontend (ayrı terminal)
cd frontend && npm install && npm run dev
```

- React geliştirme: `http://localhost:5173`
- Flask API: `http://localhost:5000`

### Docker

```bash
docker compose up --build
# http://localhost:5000
```

> **Not:** Windows Docker'da Arduino seri port aktarımı desteklenmez. ESP32 + WiFi kullanımı bu sorunu ortadan kaldırır.

---

## Yapılandırma

Ortam değişkenleri ile yapılandırılır (bkz. `backend/config/settings.py`):

| Değişken | Varsayılan | Açıklama |
|---|---|---|
| `DB_TYPE` | `sqlite` | `sqlite` veya `mongo` |
| `ARDUINO_PORT` | `COM5` | Seri port |
| `FLASK_PORT` | `5000` | Sunucu portu |
| `MONGO_URI` | `mongodb://localhost:27017` | MongoDB URI |

---

## Teknoloji Yığını

| | Teknoloji |
|---|---|
| Frontend | React 18, Recharts, Vite |
| Backend | Python 3.11, Flask 3.1 |
| Veritabanı | SQLite / MongoDB 7 |
| Donanım | Arduino / ESP32 + DHT11/DHT22 |
| Konteyner | Docker, Docker Compose |
