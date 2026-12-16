# 3x3 Renkli Kart Okuma (Rubik Yüzü) — Digital Image Processing Dönem Projesi

**Konu 02:** Telefonla çekilmiş bir fotoğrafta 3x3 renkli hücreden oluşan kâğıt kartı bulmak,
üstten görünüşe düzeltmek ve dokuz hücrenin renk matrisini çıkarmak.

**Ekip:** Emre İncedoğan (200312015) — GitHub: [emrincedogan-creator](https://github.com/emrincedogan-creator)
> Proje tek kişi tarafından yapılmıştır. Yönergedeki ekip içi PR inceleme ve etiket kontrolü
> adımları tek kişiyle yapıldı; bu durum Rapor.md'de ayrıca açıklanmıştır.

## Yöntem özeti

Yalnızca klasik görüntü işleme kullanılır (derin öğrenme, OCR veya öğrenen sınıflandırıcı yoktur).

1. **Kart bulma** (`src/kart_bul.py`): Görüntü küçültülür, gri tonlama ve Gauss bulanıklaştırma uygulanır.
   Kenar maskesi iki yöntemle üretilebilir: **Canny** veya **uyarlamalı eşikleme**. Konturlardan dörtgen
   adayları çıkarılır (4 köşe, dışbükey, kareye yakın).
2. **Perspektif düzeltme**: Aday dörtgen homografi ile 300x300 kareye dönüştürülür. Düzeltilmiş
   görüntüde siyah çerçeve (koyu piksellerin en büyük bağlı bölgesi) aranır. Çerçeve bulunursa
   köşeler ona göre inceltilir; bulunmazsa sıradaki aday denenir. Böylece kâğıt kenarı ve desenli
   arka plan elenir.
3. **Yön bulma** (`src/yon.py`): Sol üst hücreye çizilen siyah nokta dört köşede aranır ve kart
   noktası sol üste gelecek şekilde döndürülür. Nokta yoksa veya iki köşe benzer skorluysa okuma reddedilir.
4. **Renk okuma** (`src/renk.py`): Her hücrenin ortasındaki %40'lık karenin medyan rengi alınır.
   - **Yöntem A:** HSV ton ve doygunluk eşikleri
   - **Yöntem B:** Lab uzayında elle belirlenmiş referans renklere en yakın uzaklık
   - İsteğe bağlı **beyaz dengesi** (renk kalibrasyonu): Beyaz hücre veya white-patch referansıyla kanal ölçekleme.

Bütün eşikler `src/ayarlar.py` dosyasındadır ve yalnızca geliştirme verisine bakılarak elle belirlenmiştir.

## Kurulum

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
```

## Çalıştırma

Tek fotoğraf (ara görüntüler `results/ornek/` klasörüne kaydedilir):

```bash
python src/oku.py data/sample/kart01_k3.jpg --cikti results/ornek
```

Geliştirme kümesinde 8 yöntem kombinasyonunun karşılaştırılması:

```bash
python src/degerlendir.py --kume gelistirme
```

Eşik ayarlamak için hücre renklerinin dökümü (yalnızca geliştirme kümesi):

```bash
python src/renk_incele.py
```

Seçilen yöntemle son test (yalnızca bir kez çalıştırıldı):

```bash
python src/degerlendir.py --kume test --kenar canny --renk hsv
```

## Sonuçlar (özet)

| Küme | Yöntem | 9/9 doğru | Yanlış okuma | Reddedilen |
|---|---|---|---|---|
| Geliştirme (42) | Canny + HSV | 42/42 | 0 | 0 |
| Test (18, ayrı oturum) | Canny + HSV | **15/18** | **0** | 3 |

8 kombinasyonun karşılaştırması, koşul bazlı tablolar ve hata analizi Rapor.md'dedir.

## Veri

Kartlar `python tools/kart_uret.py --cikti kartlar_A4.pdf` ile üretilip renkli yazıcıdan basılır (%100 ölçek).

Ayrıntılar için `data/README.md` dosyasına bakın. Fotoğraflar `data/images/kartNN_kC.jpg` biçiminde
adlandırılır. Etiketler `data/labels.csv` dosyasındadır.

## Örnek çıktı

`results/ornek/` klasöründe bir fotoğrafın bütün ara adımları var: orijinal, kenar maskesi, bulunan kontur,
düzeltilmiş kart, yönü düzeltilmiş kart ve okunan renk matrisi. Başarısız örnekler `results/hatalar_*` klasörlerinde,
ölçüm tabloları `results/ozet_*.md` ve `results/sonuclar_*.csv` dosyalarında.

## Bilinen sınırlamalar

- Kartın siyah, kapalı bir dış çerçevesi olmalıdır.
- Köşesinde koyu yeşil hücre olan kartlarda yeşil, yön noktasıyla karışıp okuma reddedilebiliyor.
- Çok loş ışıkta çerçeve bulunamayabiliyor.
- Lab yöntemi loş ışıkta başarısız; HSV önerilir.
- Ayrıntılı hata analizi Rapor.md'dedir.
