# Veri

## Kim, nasıl üretti

Bütün veri proje sahibi Emre İncedoğan tarafından 15–16 Aralık 2026'da üretilmiştir. Hazır veri seti kullanılmamıştır.

- **Kartlar:** `tools/kart_uret.py` ile üretilip renkli yazıcıdan A4 kâğıda %100 ölçekle basıldı ve makasla kesildi.
  Desenler doğrudan `labels.csv` dosyasından okunur; böylece basılan kart ile etiket her zaman aynıdır.
- **Kart:** 8x8 cm kare, yaklaşık 2,7 cm hücreler, 4 mm siyah dış çerçeve. Sol üst hücrenin köşesinde yön işareti olarak 8 mm çaplı siyah nokta vardır.
- **Yazıcı:** Epson L3252 (renkli mürekkep tanklı yazıcı). Yazıcı kırmızıyı ince beyaz çizgili bastı; bu, gerçek koşulun bir parçası olarak bırakıldı.
- **Kamera:** iPhone 11, flaş kapalı. Fotoğraflar WhatsApp üzerinden bilgisayara aktarıldı (WhatsApp sıkıştırması uygulanmış JPEG).

## Çekim koşulları

Çekimler gece yapıldığı için gün ışığı yerine beyaz tavan ışığı kullanıldı.

| Kod | Koşul |
|---|---|
| k1 | Düz (üstten), tavan ışığı |
| k2 | Düz (üstten), masa lambası |
| k3 | Eğik açı (yaklaşık 45°), tavan ışığı |
| k4 | Eğik açı, masa lambası |
| k5 | Loş ışık (oda ışıkları kapalı) |
| k6 | Desenli zemin (halı / desenli yüzey) |

Kart her çekimde farklı bir yöne döndürülerek konmuştur; yön işareti bu yüzden gereklidir.

## Dosya adları

`images/kartNN_kC.jpg` → NN: kart numarası (01–10), C: koşul kodu (1–6).

Orijinal WhatsApp dosya adlarından bu adlara eşleştirme, çekim sırasına ve her fotoğrafa tek tek bakılarak yapıldı
(kart deseni ve nokta konumu, düz/eğik, loş, desenli zemin görselden belirlendi). Test oturumunun eşleştirmesi
`test_eslesme.json` dosyasındadır. **Test oturumunda** WhatsApp dosya sırası çekim sırasını tam korumadı. Her kartın
iki düz ve iki eğik fotoğrafı arasında hangisinin tavan ışığı, hangisinin lamba olduğu kesin belirlenemedi; bu
çiftler sırayla k1/k2 ve k3/k4 olarak adlandırıldı. Düz/eğik, loş ve desenli zemin ayrımı kesindir.

## Etiket biçimi

`labels.csv` dosyasının sütunları: `kart, renkler, kume`

- `renkler`: Nokta sol üstteyken soldan sağa, yukarıdan aşağı 9 harf.
  `B` beyaz, `S` sarı, `K` kırmızı, `T` turuncu, `Y` yeşil, `M` mavi.
- `kume`: `gelistirme` veya `test`

Etiketler kartlar basılmadan önce yazılmıştır ve kartlar bu dosyadan üretilmiştir.

## Geliştirme / test ayrımı

- **Geliştirme (%70):** Kart 01–07, 42 fotoğraf (1. çekim oturumu, koyu halı zemin).
- **Test (%30):** Kart 08–10, 18 fotoğraf (2. çekim oturumu, yeşil kumaş zemin, farklı desenli yüzey).

Ayrım kart bazındadır: Aynı kartın fotoğrafları iki kümeye birden girmez.

`test_oturum1_kullanilmadi/`: Test kartlarının 1. oturumda çekilen 18 fotoğrafı. Siyah algılama eşiği düzeltilirken
bu fotoğraflar da görüldüğü için yönerge gereği testte **kullanılmadı**; yerine 2. oturum çekildi.

## Örnek veri

- `sample/kart01_k3.jpg`: Gerçek bir geliştirme fotoğrafı (eğik, tavan ışığı).
- `sample/sentetik_ornek.jpg`: `tools/sentetik_kart.py` ile üretilmiş sentetik görüntü; yalnızca kod denemesi içindir.
