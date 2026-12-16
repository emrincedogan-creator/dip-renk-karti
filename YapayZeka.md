# Yapay Zekâ Kullanım Kaydı

Bu dosyadaki oturum kayıtları yapay zekâ yardımıyla hazırlanır. Her kayıt, yalnızca belirtilen oturumun erişilebilir bağlamını kapsar. Öğrenciler kayıtları kontrol etmekten, kaynakları doğrulamaktan ve teslim edilen çalışmanın tamamını açıklayabilmekten sorumludur.

## Oturum 1 — 2026-12-14

### Oturum bilgileri
- Katılan öğrenci veya öğrenciler: Emre İncedoğan (200312015)
- Kullanılan araç ve biliniyorsa model: Claude (Anthropic), Claude Opus 5.5
- Çalışmanın amacı: Proje yönergesini incelemek, konu seçmek (Konu 02), proje iskeletini ve ilk çalışan işlem zincirini kurmak.
- İlgili uygulama commit'i veya pull request: PR #1–#4: https://github.com/emrincedogan-creator/dip-renk-karti/pulls?q=is%3Apr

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
| README, data/README, Rapor ve Literatür şablonları | dokümantasyon | README.md, data/README.md, Rapor.md, Literatur.md | dosyaya uygulandı (şablon; Oturum 2'de gerçek sonuçlarla dolduruldu) |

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
- Yapay zekâ çıktısında neyi değiştirdik veya reddettik, neden? Önerilen konular arasından en hızlı ve malzemesi evde bulunan Konu 02'yi seçtim. Projeyi tek başıma yaptığım için ekip görev dağılımı önerisini kullanmadım.
- Hangi kodu ve sonucu kendimiz kontrol ettik? Bu oturumda yalnızca sentetik görüntülerle test yapıldı; gerçek kontrol Oturum 2'dedir.
- Önerilen kaynaklardan hangilerini kendimiz okuyup doğruladık? Bu oturumda kaynak önerilmedi.
- Yapay zekânın kaynak bilgisi veya yorumunda hangi düzeltmeleri yaptık? Yok.
- Bu oturumda ne öğrendik? Kartın kalın siyah çerçevesinin kontur ve homografi ile bulunup düzeltilebileceğini, rengin HSV'de ton (H) ile ışık şiddetinden bağımsız okunabileceğini öğrendim.
- Kaydı kontrol eden öğrenciler: Emre İncedoğan

## Oturum 2 — 2026-12-16

### Oturum bilgileri
- Katılan öğrenci veya öğrenciler: Emre İncedoğan (200312015)
- Kullanılan araç ve biliniyorsa model: Claude (Anthropic), Claude Opus 5.5
- Çalışmanın amacı: Yazdırılabilir kart şablonu, gerçek fotoğrafların adlandırılması, gerçek veriye göre düzeltmeler, deney, test ve rapor.
- İlgili uygulama commit'i veya pull request: PR #1–#4: https://github.com/emrincedogan-creator/dip-renk-karti/pulls?q=is%3Apr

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

Hiçbir kaynağın tam metni okunmadı. Değerlendirme paragrafı yapay zekâ tarafından yazıldı ve deney sonuçlarıyla ilişkilendirildi.


### Doğrulama ve açık sorunlar
- Geliştirme (42 fotoğraf): Canny+HSV 42/42 tam doğru; Lab 33–34/42 (loşta 0/7). Yapay zekâ tarafından çalıştırıldı.
- Test (18 fotoğraf, 2. oturum, yöntem önceden seçildi, bir kez çalıştırıldı): 15/18 tam doğru, 0 yanlış okuma, 3 yön reddi.
- Test hatalarının nedeni incelendi (yeşil köşe, loşta çerçeve kaybı), ancak test sonucuna göre parametre değiştirilmedi.
- Test oturumunda iki düz ve iki eğik çekimin hangisinin tavan ışığı, hangisinin lamba olduğu kesin bilinmiyor.
- Kodun öğrencinin bilgisayarında çalıştığı doğrulanmadı.

### Öğrencinin dolduracağı bölüm
- Yapay zekâ çıktısında neyi değiştirdik veya reddettik, neden? Kartları elle çizmek yerine yazıcıdan basmaya karar verdim; renkler tutarlı oldu ve zaman kazandım. Çekimler gece yapıldığı için gün ışığı koşulunu tavan ışığıyla değiştirdik. Test kartlarının ilk fotoğrafları ayar sırasında görüldüğü için onları kullanmadık ve yeniden çektim.
- Hangi kodu ve sonucu kendimiz kontrol ettik? Kodu kendi bilgisayarımda çalıştırdım; tek fotoğraf okuma (kart01_k3) doğru sonucu verdi ve geliştirme deneyinde 8 kombinasyonun sonuçları raporla aynı çıktı (Canny + HSV 42/42).
- Önerilen kaynaklardan hangilerini kendimiz okuyup doğruladık? Kaynakların künye bilgileri yayıncı kayıtlarından kontrol edildi; tam metinleri okumadık, tablodaki özetler abstract bölümlerine dayanıyor.
- Yapay zekânın kaynak bilgisi veya yorumunda hangi düzeltmeleri yaptık? Düzeltme gerekmedi.
- Bu oturumda ne öğrendik? Basılı siyahın fotoğrafta gri çıktığını ve eşiğin buna göre seçilmesi gerektiğini; test verisinin parametre ayarından tamamen ayrı tutulması gerektiğini; HSV'nin loş ışıkta Lab'dan çok daha kararlı olduğunu; emin olunmayan durumda okumayı reddetmenin yanlış okumaktan daha iyi olduğunu öğrendim.
- Kaydı kontrol eden öğrenciler: Emre İncedoğan
