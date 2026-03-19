# Akıllı Ev Güvenlik Paneli

## Clean Architecture Yapısı

```
akilli-ev/
│
├── domain/                # İş kuralları ve veri modelleri
│   ├── __init__.py
│   └── models.py          # SensorReading, User vb.
│
├── repository/            # Veri erişim katmanı (veritabanı işlemleri)
│   ├── __init__.py
│   └── sensor_repository.py
│
├── service/               # İş mantığı (domain + repository'yi birleştirir)
│   ├── __init__.py
│   └── sensor_service.py
│
├── api/                   # Flask route'ları (dış dünya ile iletişim)
│   ├── __init__.py
│   └── sensor_routes.py
│
├── arduino_reader/        # Arduino serial port okuyucu
│   ├── __init__.py
│   └── reader.py
│
├── config/                # Ayarlar
│   ├── __init__.py
│   └── settings.py
│
├── app.py                 # Uygulamayı başlatan dosya
└── requirements.txt
```

## Katmanlar Ne İşe Yarar?

- **Domain**: "Sensör verisi nedir?" sorusunun cevabı. Hiçbir kütüphaneye bağımlı değil.
- **Repository**: "Veriyi nereye kaydedeyim?" → SQLite, PostgreSQL, dosya fark etmez.
- **Service**: "Veriyi kaydetmeden önce ne yapayım?" → Doğrulama, dönüştürme.
- **API**: "Dış dünya bana nasıl ulaşsın?" → HTTP endpoint'leri.
- **Arduino Reader**: "Sensörden veriyi nasıl okuyayım?" → Serial port.

## Kurulum

```bash
pip install -r requirements.txt
```

## Çalıştırma

```bash
python app.py
```
