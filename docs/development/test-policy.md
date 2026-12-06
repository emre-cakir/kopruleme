# Test Politikası

## 1. Amaç

Masaüstü otomasyon testlerinin güvenli ve tekrarlanabilir yürütülmesini sağlamak.

## 2. Test grupları

### 2.1 P0 - Keşif ve erişilebilirlik

Amaç:
- Uygulama pencerelerini bulmak.
- UI Automation ağacını incelemek.
- Kontrol özelliklerini okumak.

Beklenti: Salt okunur inceleme.

### 2.2 P1 - Etkileşim ve gönderim

Amaç:
- Metin girişini doğrulamak.
- Klavye odağını kontrol etmek.
- Gönderim davranışını incelemek.

Risk: Gerçek uygulamaya mesaj gönderebilir.

Kurallar:
- Varsayılan olarak otomatik çalıştırılmaz.
- Kullanıcı kontrolünde başlatılır.
- Benzersiz test mesajları kullanılır.
- Hedef uygulama ve metin doğrulanır.
- Üretim konuşmalarında kontrolsüz test yapılmaz.

### 2.3 P2 - Yanıt inceleme ve çıkarma

Amaç:
- UIA hiyerarşisini incelemek.
- Mesaj rollerini ayırt etmek.
- Yanıt içeriğini çıkarmak.
- Mesaj sırasını doğrulamak.

Beklenti: Salt okunur inceleme.

## 3. Test raporları

Bütün raporlar tests/reports/ dizinine yazılır.

Test dosyaları proje kökünü __file__ üzerinden belirler. Sabit sürücü harfine bağımlılık kullanılmaz.

## 4. Çalıştırma politikası

- Testler kontrolsüz biçimde topluca çalıştırılmaz.
- P1 testleri otomatik test keşif sistemlerine dahil edilmez.
- Her testin yan etkisi önceden incelenir.
- UI etkileşimi içeren testler kullanıcı gözetiminde yürütülür.
- Başarı yalnızca rapor dosyasının oluşmasına göre değerlendirilmez.

## 5. Kabul kriterleri

1. Hedef uygulama doğru tespit edilmelidir.
2. Beklenen UIA kontrolü bulunmalıdır.
3. İşlem sonucu bağımsız biçimde doğrulanmalıdır.
4. Hata durumları raporlanmalıdır.
5. İstenmeyen yan etki oluşmamalıdır.
