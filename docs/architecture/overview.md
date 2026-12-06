# Mimari Genel Bakış

## 1. Amaç

ChatGPT Desktop ve Gemini Desktop arasında kontrollü mesaj aktarımı sağlayan masaüstü otomasyon sistemi geliştirmek.

Bu doküman hedeflenen mimariyi tanımlar. Henüz uygulanmamış bileşenler mevcut özellik olarak değerlendirilmemelidir.

## 2. Hedef mimari

```text
User Interface
      |
      v
Orchestrator
      |
      +----------------------+
      |                      |
      v                      v
ChatGPT Adapter         Gemini Adapter
      |                      |
      v                      v
ChatGPT Desktop         Gemini Desktop
      |                      |
      +----------+-----------+
                 |
                 v
          Message Processor
                 |
                 v
          Conversation Store
                 |
                 v
               SQLite
```

## 3. Bileşenler

### 3.1 Orchestrator
- Konuşma turunu yönetir.
- Uygulamalar arasındaki işlem sırasını belirler.
- Tur sınırını uygular.
- Zaman aşımı ve hata durumlarını yönetir.

### 3.2 Application Adapters
- Uygulama penceresini keşfeder.
- Mesaj giriş alanını bulur.
- Mesajı kontrollü biçimde gönderir.
- Yanıtın tamamlandığını tespit eder.
- Mesaj içeriğini çıkarır.

### 3.3 Message Processor
- Mesajları normalize eder.
- Kullanıcı ve asistan rollerini ayırır.
- Mesaj sırasını korur.
- Kod blokları, listeler ve tabloların yapısını korur.

### 3.4 Safety Controller
- Azami tur sayısını uygular.
- Acil durdurmayı sağlar.
- Yinelenen mesajları engeller.
- Zaman aşımını yönetir.
- Yan etkili işlemleri sınırlar.

### 3.5 Conversation Store

SQLite tabanlı kalıcı kayıt sistemi hedeflenmektedir.

Planlanan kayıtlar:
- Konuşma kimliği
- Tur numarası
- Mesaj rolü
- Mesaj içeriği
- Zaman damgası
- İşlem durumu
- Hata kayıtları

## 4. UI Automation

Araştırmada kullanılan araçlar:
- pywinauto
- Windows UI Automation
- comtypes
- psutil

UI Automation ağacı uygulama sürümüne ve erişilebilirlik katmanına göre değişebilir.

Sabit ekran koordinatlarına bağımlı tasarım tercih edilmemelidir.

## 5. Teknik riskler
- Chromium/WebView erişilebilirlik ağacının değişmesi.
- Klavye odağının yanlış kontrole yönelmesi.
- Yanıt tamamlanmasının yanlış algılanması.
- Mesaj içeriğinin eksik çıkarılması.
- Yinelenen mesaj gönderimi.
- Uygulama güncellemeleri nedeniyle UIA kontrollerinin değişmesi.

## 6. Tasarım ilkeleri
- Adaptör tabanlı mimari.
- Tek sorumluluk ilkesi.
- Açık durum makineleri.
- Denetlenebilir yan etkiler.
- Yapılandırılabilir zaman aşımı.
- Kalıcı loglama.
- Bağımsız test edilebilir bileşenler.
