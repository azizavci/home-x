# Home-X v2.0.0 — Akıllı Ev Sensör Paneli

Arduino veya ESP32'den sıcaklık, nem ve ışık verisi okuyup canlı bir React panosunda görüntüleyen tam yığın IoT izleme sistemi.

---

## Ekran Görüntüleri

![Ana Panel](docs/home-x-1.png)

![Işık Skalası & Veri Tablosu](docs/home-x-2.png)

---

## Özellikler

- Canlı sıcaklık & nem okumaları (1 saniyelik güncelleme)
- **LDR + Lux ışık sensörü** — ham LDR değeri ve hesaplanan lux
- **9 aktivite modu** (Uyku, Film, Romantik, Sohbet, Kitap, Mutfak, Ofis, ElIsi, Bitki)
- **Işık zonu sınıflandırması** (Karanlık → Çok Aydınlık)
- **Konfor Puanı (0–100)** — renkli ScoreBar ile anlık ışık kalitesi
- **Işık Skalası modal** — aktivite modları ve lux aralıkları tablosu
- **Veri Tablosu modal** — tüm sensör alanlarıyla son okumalar
- Geçmiş çizgi grafiği (Sıcaklık, Nem, Lux, Puan)
- Genişletilmiş istatistik çubuğu (ortalama lux ve konfor puanı dahil)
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

## Arduino Veri Formatı

Arduino / ESP32, her okumayı aşağıdaki CSV formatında gönderir:

```
id,ldr,lux,sicaklik,nem,zon,mod,puan
1,341,333,26.90,44.40,Orta,Sohbet,88
```

| Alan | Açıklama |
|---|---|
| `id` | Sıra numarası |
| `ldr` | Ham LDR sensör değeri (0–1023) |
| `lux` | Hesaplanan aydınlatma şiddeti |
| `sicaklik` | Sıcaklık (°C) |
| `nem` | Nem (%) |
| `zon` | Işık bölgesi (Karanlık, Loş, Orta, Aydınlık…) |
| `mod` | Aktivite modu (Uyku, Film, Kitap…) |
| `puan` | Konfor puanı (0–100) |

---

## API Endpoint'leri

| Endpoint | Açıklama |
|---|---|
| `GET /api/son` | En son okuma (tüm alanlar) |
| `GET /api/veriler?limit=N` | Son N okuma |
| `GET /api/istatistik` | Ortalama sıcaklık, nem, lux, puan; min/max; toplam kayıt |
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
| Donanım | Arduino / ESP32 + DHT11/DHT22 + LDR |
| Konteyner | Docker, Docker Compose |
