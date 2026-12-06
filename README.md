# Köprüleme

ChatGPT Desktop ve Google Gemini Desktop arasında kontrollü mesaj aktarımı ve çok turlu değerlendirme gerçekleştirmeyi amaçlayan Python projesi.

## 1. Amaç

Mevcut masaüstü uygulaması oturumlarını kullanarak iki yapay zekâ uygulamasını koordine etmek. Mevcut kapsamda API entegrasyonu bulunmamaktadır.

## 2. Hedeflenen iş akışı

1. Kullanıcı bir görev başlatır.
2. ChatGPT yanıt üretir.
3. Yanıt Gemini'ye aktarılır.
4. Gemini yanıtı değerlendirir ve eleştirir.
5. ChatGPT eleştiriyi değerlendirerek yanıtını iyileştirir.
6. Belirlenen tur sınırında süreç durur.

## 3. Mevcut durum

- ChatGPT ve Gemini pencerelerinin keşfi doğrulandı.
- UI Automation kontrolleri incelendi.
- Metin girişi ve gönderim mekanizmaları araştırıldı.
- Yanıt çıkarma yöntemleri incelendi.
- Testler P0, P1 ve P2 gruplarına ayrıldı.
- Test raporları ortak dizine taşındı.
- Üretim orkestrasyon motoru henüz oluşturulmadı.

Proje araştırma, doğrulama ve geliştirme aşamasındadır.

## 4. Gereksinimler

- Windows 11
- Python 3.13
- ChatGPT Desktop
- Google Gemini Desktop

## 5. Kurulum

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 6. Dizin yapısı

```text
DesktopBridge/
├── src/
├── docs/
│   ├── architecture/
│   └── development/
├── tests/
│   ├── p0/
│   ├── p1/
│   ├── p2/
│   └── reports/
├── .gitignore
├── README.md
└── requirements.txt
```

## 7. Güvenlik ilkeleri

- P1 testleri varsayılan olarak otomatik çalıştırılmaz.
- Gerçek mesaj gönderimi yan etki oluşturur.
- Gönderim testleri kullanıcı kontrolünde yürütülür.
- CAPTCHA veya güvenlik kontrolleri aşılmaz.
- Parola, oturum çerezi ve erişim tokenı okunmaz.
- Azami tur sınırı ve acil durdurma mekanizması uygulanacaktır.

## 8. Yol haritası

1. Araştırma testlerini iyileştirmek.
2. UI Automation katmanını adaptörlere ayırmak.
3. Mesaj gönderme ve çıkarma mekanizmalarını geliştirmek.
4. Kontrollü orkestrasyon motorunu oluşturmak.
5. SQLite tabanlı konuşma deposu eklemek.
6. PySide6 tabanlı masaüstü arayüzü geliştirmek.

## 9. Dokümantasyon

- [Mimari genel bakış](docs/architecture/overview.md)
- [Test politikası](docs/development/test-policy.md)
