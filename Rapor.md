# Rapor: 3x3 Renkli Kart Okuma (Konu 02)

**Hazırlayan:** Emre İncedoğan, 200312015. Proje tek kişiyle yapılmıştır.

## 1. Problem

Telefonla farklı açı ve ışıklarda çekilmiş bir fotoğrafta 3x3 renkli kâğıt kartı bulmak, üstten görünüşe
düzeltmek ve 9 hücrenin rengini doğru sırada okumak. Renkler: beyaz (B), sarı (S), kırmızı (K),
turuncu (T), yeşil (Y), mavi (M).

**İleri hedef:** Kart fotoğrafta hangi yöne dönük olursa olsun, sol üst hücredeki siyah referans
noktasıyla doğru okuma yönünü bulmak. Yön belirsizse yanlış okumak yerine okumayı reddetmek.

Yalnızca klasik görüntü işleme kullanıldı. Derin öğrenme, OCR veya öğrenen sınıflandırıcı (k-NN, SVM) yoktur.
Bütün eşikler geliştirme verisine bakılarak elle belirlendi.

## 2. Yöntem ve gerekçesi

| Adım | Yöntem | Neden |
|---|---|---|
| Ön işleme | Uzun kenarı 1000 px'e küçültme, gri tonlama, 5x5 Gauss | Telefon çözünürlüğünden bağımsız ve kararlı parametreler |
| Kenar maskesi | **A: Canny** (50/150) + genişletme / **B: Uyarlamalı eşikleme** (51 blok) + morfolojik kapama | Kartın kalın siyah çerçevesi güçlü kenar verir; iki yaklaşım karşılaştırıldı |
| Aday dörtgen | Kontur → approxPolyDP → 4 köşe, dışbükey, alan oranı %2–95, en-boy < 1,6 | Geometrik kurallarla kart dışındaki şekilleri elemek |
| Perspektif düzeltme | 4 nokta homografi, 300x300 piksel | Eğik çekimde hücreler yamuk görünür; düzeltince her hücrenin yeri sabitlenir |
| Çerçeveye oturtma | Düzeltilmiş görüntüde siyah mürekkep maskesinin en büyük bölgesi → iç köşeler → ikinci homografi | İlk aday çoğu zaman kâğıdın kenarıdır; asıl çerçeveye inmek gerekir. Çerçevesi olmayan adaylar (desenli zemin, masa) elenir |
| Siyah maskesi | Düşük doygunluk (S < 90) **ve** kâğıdın %70'inden koyu (V) | Basılı siyah fotoğrafta koyu **gri** çıkıyor; sabit düşük eşik çalışmadı (bkz. 6.1) |
| Yön | Dört köşe penceresinde (%8–18) siyah piksel oranı; en yüksek köşe ikinciden 1,8 kat fazla değilse **ret** | Nokta yalnız bir köşede bulunur; belirsiz durumda yanlış okumamak için |
| Renk A: HSV | Hücre ortasındaki %40'lık karenin medyanı → S düşük ve V yüksekse beyaz, değilse ton (H) aralığı | Ton, ışığın şiddetinden az etkilenir |
| Renk B: Lab | Aynı örnek → Lab'da referans renklere ağırlıklı en yakın uzaklık (L ağırlığı 0,5) | Algısal renk uzaklığı |
| Kalibrasyon | İsteğe bağlı beyaz dengesi: beyaz hücre veya white-patch ile kanal ölçekleme | Sarı lamba ışığının renk sapmasını düzeltmek için |

## 3. Veri

- Kartlar `tools/kart_uret.py` ile üretilip renkli yazıcıda basıldı (8x8 cm). Etiketler basımdan önce `labels.csv` dosyasında vardı.
- 10 kart × 6 koşul. Koşullar: düz/tavan ışığı, düz/lamba, eğik/tavan ışığı, eğik/lamba, loş, desenli zemin.
- **Geliştirme:** kart 01–07, 42 fotoğraf. **Test:** kart 08–10, 18 fotoğraf, ayrı ve yeni bir çekim oturumunda (farklı zemin).
- Ayrım kart bazındadır; aynı kart iki kümeye girmez. Ayrıntılar `data/README.md` dosyasında.

## 4. Karşılaştırmalı deney (geliştirme kümesi, 42 fotoğraf)

Karşılaştırılan seçenekler: kenar yöntemi × renk uzayı × beyaz dengesi = 8 kombinasyon (`python src/degerlendir.py --kume gelistirme`).

| Kenar | Renk | Beyaz dengesi | Hücre doğruluğu | 9/9 doğru oranı |
|---|---|---|---|---|
| Canny | HSV | yok | **1,000** | **1,000 (42/42)** |
| Canny | HSV | var | 0,995 | 0,976 (41/42) |
| Canny | Lab | yok | 0,931 | 0,786 (33/42) |
| Canny | Lab | var | 0,929 | 0,786 (33/42) |
| Uyarlamalı | HSV | yok | 1,000 | 1,000 (42/42) |
| Uyarlamalı | HSV | var | 0,995 | 0,976 (41/42) |
| Uyarlamalı | Lab | yok | 0,931 | 0,786 (33/42) |
| Uyarlamalı | Lab | var | 0,931 | 0,810 (34/42) |

Bütün kombinasyonlarda kart 42 fotoğrafın hepsinde bulundu ve yön hiç reddedilmedi.

**Koşullara göre 9/9 doğru oranı (Canny ile):**

| Koşul | HSV | HSV + denge | Lab | Lab + denge |
|---|---|---|---|---|
| Düz, tavan ışığı | 1,00 | 1,00 | 1,00 | 1,00 |
| Düz, lamba | 1,00 | 1,00 | 1,00 | 1,00 |
| Eğik, tavan ışığı | 1,00 | 0,86 | 1,00 | 1,00 |
| Eğik, lamba | 1,00 | 1,00 | 0,71 | 0,71 |
| **Loş** | **1,00** | 1,00 | **0,00** | **0,00** |
| Desenli zemin | 1,00 | 1,00 | 1,00 | 1,00 |

**Yorum:**
- **Kenar yöntemi farkı yok.** Asıl ayırt edici adım çerçeveye oturtma olduğu için Canny ve uyarlamalı eşikleme aynı sonucu verdi.
- **HSV, Lab'dan açıkça iyi.** Lab'ın hatalarının çoğu loş ışıkta: Işık azalınca Lab'ın L ve renk (a, b) değerleri birlikte değişiyor, referans renklere uzaklık artıyor. HSV'nin tonu (H) ise aynı kalıyor. Lab referanslarını önce tahmini değerlerle denedik (9/9 oranı 0,69). Sonra geliştirme verisindeki medyan renklere elle güncelledik (0,79). İkisi de HSV'nin gerisinde kaldı. Literatürde de sonuç göreve bağlı: Bora ve ark. (2015) bölütlemede HSV'yi, Bello-Cerezo ve ark. (2016) malzeme sınıflandırmasında CIELAB'ı daha iyi bulmuş. Bizim düz renkli hücrelerde ışık şiddeti değişince tonun sabit kalması belirleyici oldu (bkz. Literatur.md).
- **Beyaz dengesi bu veride işe yaramadı.** Tavan ışığı ile lamba arasında renk sıcaklığı farkı küçük çıktı: Etiketleme sırasında test oturumu fotoğraflarında ölçüldüğünde beyaz kâğıdın R−B farkı bütün koşullarda yaklaşık 24–36 arasındaydı. Bu ölçüm yalnızca koşul etiketlemesi için yapıldı, hiçbir parametre buna göre değiştirilmedi. Beyaz dengesi bir fotoğrafta (kart06, eğik) hataya bile yol açtı.
- **Desenli zemin sorun çıkarmadı.** Siyah çerçeve kontrolü, zemindeki dörtgenleri eledi.

**Seçilen yöntem:** Canny + HSV + beyaz dengesi yok. Hem en yüksek sonucu veriyor hem de en basit seçenek. Seçim test verisine bakılmadan yapıldı.

## 5. Test sonuçları (ayrılmış test kümesi, 18 fotoğraf, tek çalıştırma)

`python src/degerlendir.py --kume test --kenar canny --renk hsv`

| Ölçüm | Değer |
|---|---|
| 9/9 doğru okunan görüntü | **15 / 18 (%83,3)** |
| Hücre doğruluğu (reddedilenler 0 sayılarak) | %83,3 |
| Okunan görüntülerde hücre doğruluğu | **%100 (135/135 hücre)** |
| **Yanlış okuma** | **0** |
| Yön belirsiz diye reddedilen | 3 |
| Kart bulunamayan | 0 |

| Koşul | 9/9 doğru |
|---|---|
| Düz, tavan ışığı | 2/3 |
| Düz, lamba | 3/3 |
| Eğik, tavan ışığı | 3/3 |
| Eğik, lamba | 3/3 |
| Loş | 1/3 |
| Desenli zemin | 3/3 |

Sistem hiçbir kartı yanlış okumadı; emin olmadığı 3 fotoğrafı reddetti. Testteki düşüş geliştirme
kümesine göre beklenen bir durum. Nedenleri aşağıda.

## 6. Hata analizi

### 6.1 Geliştirme sırasında bulunan hata: basılı siyah gri çıkıyor
İlk sürüm siyahı "parlaklığı en parlak bölgenin %40'ından az" olarak tanımlıyordu (sentetik veride çalışıyordu).
Gerçek fotoğraflarda basılı siyah koyu gri çıktı. Bu yüzden çerçeve bulunamadı, kâğıdın kenarı kart sanıldı
ve fotoğrafların çoğunda yön "belirsiz" diye reddedildi. Siyah tanımı "düşük doygunluk + kâğıda göre koyu"
olarak değiştirildi ve yön penceresi kartın gerçek ölçüsüne göre daraltıldı.

**Not:** Bu düzeltme yapılırken ilk çekim oturumundaki test kartlarının fotoğrafları da görüldü. Yönerge
gereği o fotoğraflar testten çıkarıldı (`data/test_oturum1_kullanilmadi/`) ve test kartları yeni bir oturumda
yeniden çekildi. Raporlanan test sonuçları yalnızca bu yeni oturumdandır.

### 6.2 Test hatası 1–2: kart08, düz/tavan ışığı ve loş (yön reddedildi)
`results/hatalar_test/` → kart08_k1, kart08_k5

Kart 08'in **iki çapraz köşesi de yeşil** (sol üst ve sağ alt). Basılı yeşil, koyu ve doygunluğu en düşük renk
(geliştirme medyanı S≈104, V≈183). Bu iki fotoğrafta yeşil hücrelerin bir kısmı "siyah" maskesine girdi. Sağ alt
köşenin skoru 0,72–1,00'a çıktı, nokta olan köşeyle yarıştı ve yön belirsiz diye reddedildi. Geliştirme
kümesinde iki köşesi yeşil olan kart olmadığı için bu durum orada görülmedi.
**Olası çözüm:** Siyah maskesinde doygunluk eşiğini düşürmek, ya da köşe penceresinde koyu ve **yuvarlak**
bir bileşen aramak. Test sonucuna göre parametre değiştirmek yasak olduğu için bu düzeltme uygulanmadı.

### 6.3 Test hatası 3: kart10, loş ışık (yön reddedildi)
`results/hatalar_test/` → kart10_k5

Loş ışıkta kâğıt ile siyah çerçeve arasındaki fark azaldı. Çerçeveye oturtma başarısız oldu ve düzeltme
kâğıdın kenarında kaldı. Bu yüzden siyah çerçevenin kendisi dört köşe penceresine de girdi (skorlar 0,24–0,74)
ve yön belirsiz kaldı.

### 6.4 Gözlenen diğer zayıflıklar
- Yazıcı kırmızıyı beyaz çizgili bastı (ince yatay çizgiler). Hücrenin medyan rengi alındığı için okumaya etkisi olmadı, ama Lab referansında kırmızı pembeye kaydı.
- Lab yöntemi loş ışıkta tamamen başarısız (geliştirmede 7/7 hata).

## 7. İleri hedef: yön tespiti

- **Geliştirme:** 42/42 fotoğrafta yön doğru bulundu.
- **Test:** 15/18 doğru, **0 yanlış yön**, 3 ret.

Kart her fotoğrafta farklı bir yöne döndürülmüştü. Ret mekanizması amacına uygun çalıştı: Belirsiz durumda
yanlış matris üretmek yerine okumayı reddetti.

## 8. Sınırlılıklar

- Kartın kalın, kapalı bir siyah çerçevesi ve referans noktası olmalı. Elle çizilmiş, çerçevesi kopuk kartlar denenmedi.
- Koyu ve az doygun renkler (yeşil) köşede olunca yön noktasıyla karışabiliyor.
- Çok loş ışıkta çerçeve bulunamayabiliyor.
- Test kümesi küçük (3 kart, 18 fotoğraf); sonuçların belirsizliği yüksek.
- Test oturumunda her kartın düz ve eğik çekimleri arasında tavan ışığı ile lamba ayrımı kayıt sırasından kesin olarak çıkarılamadı (bkz. data/README.md). Bu yüzden koşul 1–2 ve 3–4 ayrımına dikkatli bakılmalı. Düz ve eğik ayrımı ise görselden kesin.

## 9. Katkı

Proje tek kişi tarafından yapılmıştır: Emre İncedoğan veri üretimi (baskı, kesim, 78 fotoğraf), kod, deneyler ve rapor.
Yönergedeki ekip içi PR inceleme ve etiket kontrolü yapılamadı. Bunun yerine her bileşen ayrı bir branch ve
pull request ile eklendi. Etiketler kod tarafından basılan desenden geldiği için etiket hatası riski düşüktür.
Yapay zekâ desteği YapayZeka.md dosyasında kayıtlıdır.
