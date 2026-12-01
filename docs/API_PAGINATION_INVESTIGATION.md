
# API Sayfalama Davranışı İncelemesi

## 1. İncelemenin Amacı

Roketfy Trendyol Search API'sine gönderilen pageSize
parametresinin dönen ürün sayısıyla tutarlı olup olmadığını
incelemek.

## 2. İncelenen İstek

- Platform: Trendyol
- Arama sorgusu: Lenovo IdeaPad Slim 3
- İstenen sayfa: 1
- İstenen pageSize: 3
- Sıralama: SCORE

## 3. API Yanıtı

| Alan | Değer |
|---|---:|
| İstenen sayfa | 1 |
| İstenen pageSize | 3 |
| API page | 1 |
| API pageSize | 3 |
| Dönen ürün sayısı | 36 |
| Toplam sonuç | 4680 |
| hasNextPage | True |
| Tüketilen kredi | 1 |

## 4. Ürün Pozisyonları

- İlk ürün pozisyonu: 1
- Son ürün pozisyonu: 36
- Benzersiz pozisyon sayısı: 36
- Pozisyonlar kesintisiz: 1-36

## 5. Tespit

İstenen pageSize değeri 3 olmasına rağmen API 36 ürün döndürmüştür.

API yanıtındaki pageSize alanı yine 3 değerini göstermektedir.

Dolayısıyla istenen sayfa boyutu ile gerçek ürün sayısı arasında
uyuşmazlık bulunmaktadır.

## 6. Henüz Bilinmeyenler

- API neden 36 ürün döndürüyor?
- pageSize parametresi gerçek ürün sayısını sınırlıyor mu?
- Farklı pageSize değerleri ürün sayısını etkiliyor mu?
- Sonraki sayfaya geçildiğinde ürün pozisyonları nasıl değişiyor?

Bu sorular henüz gerçek API denemeleriyle doğrulanmamıştır.

## 7. Alınan Teknik Kararlar

- Mevcut API yanıtı değiştirilmeden saklanacaktır.
- Dönen ürünlerin tamamı korunacaktır.
- pageSize davranışı kesinleşmeden toplu sayfalama
  otomasyonu geliştirilmeyecektir.
- Yeni API çağrıları öncesinde kredi maliyeti kontrol edilecektir.
- Sayfalama analizi analyze_pagination() fonksiyonuyla
  otomatik olarak yapılacaktır.

## 8. Sonuç

Sayfalama uyuşmazlığı tespit edilmiş ve mevcut veri üzerinde
doğrulanmıştır.

API'nin bu davranışının nedeni henüz bilinmemektedir.


## 9. Resmî Dokümantasyon Kontrolü

İnceleme tarihi: 29.11.2026

Roketfy Trendyol Product Search dokümantasyonu incelenmiştir.

Kaynak:
https://data.roketfy.com/docs/trendyol/search

Dokümantasyona göre:

- page: 1 tabanlı sayfa numarasıdır.
- pageSize: 1-72 arasında ürün sayısını belirtir.
- 72, Trendyol mağazasının kullandığı sayfa boyutudur.
- Başarılı Search isteği 1 kredi tüketir.
- Endpoint sayfalıdır.
- Batch Task ile tüm sayfalar otomatik toplanabilir.
- Batch Task kullanıldığında da sayfa başına 1 kredi tüketilir.

### Dokümantasyon ile Gerçek Yanıtın Karşılaştırılması

İstenen pageSize: 3

Dokümantasyona göre beklenen ürün sayısı: 3

Gerçek dönen ürün sayısı: 36

Sonuç: Dokümantasyonda tanımlanan davranış ile gözlemlenen
API yanıtı arasında uyuşmazlık vardır.

### Güncel Teknik Karar

API davranışı kontrollü bir testle doğrulanana kadar
çok markalı toplu veri toplama başlatılmayacaktır.
