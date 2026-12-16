# Yapay Zekâ Kullanım Kaydı

Bu dosyadaki oturum kayıtları yapay zekâ yardımıyla hazırlanır. Her kayıt, yalnızca belirtilen oturumun erişilebilir bağlamını kapsar. Öğrenciler kayıtları kontrol etmekten, kaynakları doğrulamaktan ve teslim edilen çalışmanın tamamını açıklayabilmekten sorumludur.

## Oturum 1 — 2026-12-14

### Oturum bilgileri
- Katılan öğrenci veya öğrenciler: Emre İncedoğan (200312015)
- Kullanılan araç ve biliniyorsa model: Claude (Anthropic), Claude Opus 5.5
- Çalışmanın amacı: Proje yönergesini incelemek, konu seçmek (Konu 02), proje iskeletini ve ilk çalışan işlem zincirini kurmak.
- İlgili uygulama commit'i veya pull request: [öğrenci sonradan ekleyecek]

### Yapay zekâ katkısı

| İş | Katkı türü | İlgili dosya veya fonksiyon | Uygulama durumu |
|---|---|---|---|
| Yönergenin özeti ve konu karşılaştırması | kavram açıklama, yöntem önerisi | — | öneri |
| Kart bulma: Canny / uyarlamalı eşik, dörtgen aday eleme, homografi, çerçeveye oturtma | kod üretimi | src/kart_bul.py | dosyaya uygulandı, sentetik görüntüde test edildi |
| Yön işareti tespiti ve döndürme | kod üretimi | src/yon.py | dosyaya uygulandı, sentetik görüntüde test edildi |
| HSV eşik ve Lab en yakın referans renk sınıflandırma, beyaz dengesi | kod üretimi | src/renk.py, src/ayarlar.py | dosyaya uygulandı, sentetik görüntüde test edildi; eşikler gerçek veriyle ayarlanmadı |
| Tek görüntü okuma ve ara çıktı kaydı | kod üretimi | src/oku.py | dosyaya uygulandı, test edildi |
| 8 kombinasyonluk değerlendirme betiği | kod üretimi, test hazırlama | src/degerlendir.py | dosyaya uygulandı, sentetik veride test edildi |
| Eşik ayarlama yardımcısı | kod üretimi | src/renk_incele.py | dosyaya uygulandı, gerçek veride çalıştırılmadı (doğrulanmadı) |
| Yazdırılabilir kart şablonu üretici (A4 PDF, desenler labels.csv'den) ve 10 kartlık renk deseni önerisi | kod üretimi, test hazırlama | tools/kart_uret.py, data/labels.csv | dosyaya uygulandı; PDF'ten kırpılan iki kart (biri döndürülmüş) doğru okundu, basılı kartla test edilmedi |
| Sentetik kart üretici | test hazırlama | tools/sentetik_kart.py | dosyaya uygulandı, test edildi |
| README, data/README, Rapor ve Literatür şablonları | dokümantasyon | README.md, data/README.md, Rapor.md, Literatur.md | dosyaya uygulandı (şablon; sonuçlar öğrenci tarafından doldurulacak) |

### Yöntem ve ders kapsamına uygunluk
- Kullanılan yöntemler: gri tonlama, Gauss filtresi, Canny, uyarlamalı eşikleme, morfolojik kapama, kontur ve çokgen yaklaşımı, homografi, HSV ve Lab renk uzayları, elle belirlenmiş eşikler, beyaz dengesi. Hepsi klasik görüntü işleme yöntemleridir.
- Lab yönteminde referans renkler elle yazılmış sabitlerdir. Veriden otomatik öğrenme (k-NN, SVM vb.) yapılmaz. `renk_incele.py` yalnızca değerleri gösterir; eşikler öğrenci tarafından elle güncellenir.
- Ders sınırıyla çelişen bir öneri yapılmadı.

### Literatür taramasına yapay zekâ katkısı
Bu oturumda literatür taramasına katkı sağlanmadı.

### Doğrulama ve açık sorunlar
- Çalıştırılan test: `tools/sentetik_kart.py` ile üretilen 10 sentetik kart × 6 koşul (60 görüntü). Geliştirme kümesinde (42 görüntü) en iyi kombinasyon yaklaşık %96 hücre doğruluğu verdi. Beyaz dengesi lamba koşulunu düzeltti. Loş koşulda beyaz hücreler HSV yönteminde yanlış okundu.
- İlk sürümde kâğıt kenarı veya desenli arka plan kart sanılıyordu. Düzeltilmiş görüntüde siyah çerçeve doğrulaması eklenerek giderildi (sentetik veride doğrulandı).
- Gerçek fotoğraflarla hiçbir test yapılmadı; eşikler gerçek kalem renklerine göre ayarlanmadı (doğrulanmadı).
- Sentetik sonuçlar gerçek performansı göstermez ve raporda gerçek sonuç olarak sunulmamalıdır.

### Öğrencinin dolduracağı bölüm
- Yapay zekâ çıktısında neyi değiştirdik veya reddettik, neden?
- Hangi kodu ve sonucu kendimiz kontrol ettik?
- Önerilen kaynaklardan hangilerini kendimiz okuyup doğruladık?
- Yapay zekânın kaynak bilgisi veya yorumunda hangi düzeltmeleri yaptık?
- Bu oturumda ne öğrendik?
- Kaydı kontrol eden öğrenciler:

## Oturum 2 — 2026-12-16

### Oturum bilgileri
- Katılan öğrenci veya öğrenciler: Emre İncedoğan (200312015)
- Kullanılan araç ve biliniyorsa model: Claude (Anthropic), Claude Opus 5.5
- Çalışmanın amacı: Yazdırılabilir kart şablonu, gerçek fotoğrafların adlandırılması, gerçek veriye göre düzeltmeler, deney, test ve rapor.
- İlgili uygulama commit'i veya pull request: [öğrenci sonradan ekleyecek]

### Yapay zekâ katkısı

| İş | Katkı türü | İlgili dosya veya fonksiyon | Uygulama durumu |
|---|---|---|---|
| Vektörel A4 kart şablonu (8 cm kart, kenar payı, 50 mm ölçek çizgisi) | kod üretimi | tools/kart_uret.py | dosyaya uygulandı; PDF'ten kırpılan 3 kart doğru okundu; öğrenci baskıyı yaptı |
| WhatsApp fotoğraflarını kart ve koşula eşleme, yeniden adlandırma | test hazırlama | data/images, data/test_eslesme.json | dosyaya uygulandı; eşleme görsel olarak yapıldı (ayrıntı data/README.md) |
| Siyah maskesinin "düşük doygunluk + kâğıda göre koyu" olarak değiştirilmesi, çerçeveye oturtmada kenar şeridi temizliği, aday dörtgenlerin sırayla denenmesi | hata ayıklama, kod üretimi | src/kart_bul.py (koyu_maske, cerceveye_oturt, kart_bul), src/yon.py | dosyaya uygulandı, geliştirme verisinde test edildi |
| Yön penceresinin kart ölçüsüne göre (%8–18) ayarlanması | hata ayıklama | src/ayarlar.py | dosyaya uygulandı, test edildi |
| Lab referans renklerinin geliştirme medyanlarıyla güncellenmesi | sonuç yorumlama | src/ayarlar.py, src/renk_incele.py | dosyaya uygulandı, test edildi |
| 8 kombinasyonluk geliştirme deneyi ve tek seferlik test çalıştırması | test hazırlama, sonuç yorumlama | src/degerlendir.py, results/ | çalıştırıldı |
| Rapor, README, data/README güncellemesi | dokümantasyon, sonuç yorumlama | Rapor.md, README.md, data/README.md | dosyaya uygulandı |

### Yöntem ve ders kapsamına uygunluk
- Kullanılan yöntemler klasik görüntü işlemedir: HSV/Lab renk uzayı, eşikleme, morfoloji, kontur, homografi, elle belirlenmiş eşikler.
- Lab referans renkleri geliştirme verisindeki medyan değerlerden **elle** kopyalandı. Bu, yönergedeki "renk aralıkları geliştirme verisinde elle belirlenebilir" maddesine dayanır; otomatik eğitim yapılmadı. Öğrencinin bunun kabul edilebilirliğini değerlendirmesi önerilir.
- **Yönerge ihlali riski ve düzeltmesi:** Siyah eşiği düzeltilirken 1. oturumdaki test kartı fotoğrafları da görüldü (toplu ön izleme ve bir test fotoğrafında hata ayıklama). Yapay zekâ bunu fark etti, öğrenciden test kartlarını yeni bir oturumda yeniden çekmesini istedi. Eski test fotoğrafları `data/test_oturum1_kullanilmadi/` klasörüne ayrıldı.

### Literatür taramasına yapay zekâ katkısı

| Kaynak veya arama konusu | Yapay zekânın yaptığı işlem | Erişim ve doğrulama durumu | Literatur.md dosyasına katkı |
|---|---|---|---|
| Canny (1986), IEEE TPAMI | kaynak bulma, özetleme | özet okundu; DOI, cilt ve sayfa Crossref/dergi kayıtlarından doğrulandı | dosyaya eklendi |
| Suzuki & Abe (1985), CVGIP | kaynak bulma, özetleme | özet okundu; DOI dblp kaydından doğrulandı | dosyaya eklendi |
| Gijsenij, Gevers, van de Weijer (2011), IEEE TIP | kaynak bulma, özetleme | özet ve tanıtım sayfası okundu; DOI doğrulandı | dosyaya eklendi |
| Bora, Gupta, Khan (2015), arXiv:1506.01472 | kaynak bulma, yöntem karşılaştırma | özet okundu; yayın yeri (dergi) doğrulanmadı | dosyaya eklendi |
| Bello-Cerezo ve ark. (2016), J. Electronic Imaging | kaynak bulma, yöntem karşılaştırma | özet okundu; DOI doğrulandı | dosyaya eklendi |
| Liu ve ark. (2019), arXiv:1901.03470 | kaynak bulma, özetleme | özet okundu; yazar listesi arXiv sayfasından alındı | dosyaya eklendi |

Hiçbir kaynağın tam metni okunmadı. Değerlendirme paragrafı taslak olarak yazıldı; öğrencinin kendi ifadesiyle düzeltmesi gerekiyor.


### Doğrulama ve açık sorunlar
- Geliştirme (42 fotoğraf): Canny+HSV 42/42 tam doğru; Lab 33–34/42 (loşta 0/7). Yapay zekâ tarafından çalıştırıldı.
- Test (18 fotoğraf, 2. oturum, yöntem önceden seçildi, bir kez çalıştırıldı): 15/18 tam doğru, 0 yanlış okuma, 3 yön reddi.
- Test hatalarının nedeni incelendi (yeşil köşe, loşta çerçeve kaybı), ancak test sonucuna göre parametre değiştirilmedi.
- Test oturumunda iki düz ve iki eğik çekimin hangisinin tavan ışığı, hangisinin lamba olduğu kesin bilinmiyor.
- Kodun öğrencinin bilgisayarında çalıştığı doğrulanmadı.

### Öğrencinin dolduracağı bölüm
- Yapay zekâ çıktısında neyi değiştirdik veya reddettik, neden?
- Hangi kodu ve sonucu kendimiz kontrol ettik?
- Önerilen kaynaklardan hangilerini kendimiz okuyup doğruladık?
- Yapay zekânın kaynak bilgisi veya yorumunda hangi düzeltmeleri yaptık?
- Bu oturumda ne öğrendik?
- Kaydı kontrol eden öğrenciler:
