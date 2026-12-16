"""Projedeki bütün elle ayarlanan sabitler tek yerde.

Eşikler ve referans renkler YALNIZCA geliştirme verisine bakılarak elle belirlenir
(src/renk_incele.py çıktısı yardımıyla). Test sonuçlarına bakarak değiştirilmez.
"""

# Düzeltilmiş (üstten görünüş) kartın kenar uzunluğu, piksel. 3'e bölünebilmeli.
WARP_BOYUT = 300

# Fotoğraf işlenmeden önce uzun kenarı bu boyuta küçültülür (hız ve parametre kararlılığı için).
MAKS_KENAR = 1000

# Kart adayı dörtgenin görüntü alanına oranı için alt ve üst sınır.
MIN_ALAN_ORANI = 0.02
MAKS_ALAN_ORANI = 0.95

# Hücrenin ortasından örnek alınan karenin, hücre kenarına oranı (0.4 = ortadaki %40'lık kare).
ORNEK_ORANI = 0.4

# Renk sınıfları ve kısa harfleri.
RENKLER = {
    "B": "beyaz",
    "S": "sarı",
    "K": "kırmızı",
    "T": "turuncu",
    "Y": "yeşil",
    "M": "mavi",
}
BILINMEYEN = "?"

# ---------------- Yöntem A: HSV eşikleri (OpenCV ölçeği: H 0-179, S ve V 0-255) ----------------
HSV_BEYAZ_MAKS_S = 60      # doygunluğu bundan düşük ve
HSV_BEYAZ_MIN_V = 120      # parlaklığı bundan yüksekse beyaz
# Ton (H) aralıkları: [alt, üst)
HSV_TON_ARALIKLARI = [
    ("K", 0, 8),
    ("T", 8, 20),
    ("S", 20, 38),
    ("Y", 38, 90),
    ("M", 90, 135),
    ("K", 165, 180),   # kırmızı ton çemberinin iki ucunda
]

# ---------------- Yöntem B: Lab uzayında en yakın referans renk ----------------
# Referanslar sRGB (R, G, B) olarak yazılır, kodda Lab'a çevrilir.
# Başlangıç değerleri tipik keçeli kalem renkleridir; geliştirme verisine göre elle güncelleyin.
LAB_REFERANS_RGB = {
    # Geliştirme kümesindeki (kart 01-07) hücrelerin medyan rengi; renk_incele.py çıktısından
    # elle kopyalandı. İlk sürümdeki tahmini değerler yorumda duruyor (deneyde karşılaştırıldı).
    "B": (230, 230, 230),   # ilk: (235, 235, 230)
    "S": (235, 209, 37),    # ilk: (240, 220, 40)
    "K": (218, 116, 121),   # ilk: (205, 40, 45)  -> basılı kırmızı beyaz çizgili, pembe görünüyor
    "T": (235, 174, 77),    # ilk: (240, 120, 35)
    "Y": (103, 183, 118),   # ilk: (40, 160, 75)
    "M": (81, 136, 239),    # ilk: (40, 85, 185)
}
LAB_L_AGIRLIGI = 0.5        # Aydınlık farkının uzaklıktaki ağırlığı (ışık değişimine dayanıklılık için < 1)
LAB_MAKS_UZAKLIK = 70.0     # En yakın referans bundan uzaksa hücre "?" (okunamadı) sayılır

# ---------------- Yön işareti (siyah nokta) ----------------
# Her köşede noktanın aranacağı pencere, kart kenarına oranla [başlangıç, bitiş].
YON_PENCERE = (0.08, 0.18)   # 8 cm kartta nokta merkezi ~%12,5, yarıçapı ~%5
YON_MIN_SKOR = 0.10         # Penceredeki koyu piksel oranı bundan azsa nokta yok sayılır
YON_MIN_FARK_ORANI = 1.8    # En iyi köşe ikinciden en az bu kadar kat koyu olmalı, yoksa yön belirsiz
