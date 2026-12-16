"""Fotoğrafta 3x3 kartı bulma ve üstten görünüşe düzeltme (homografi)."""

import cv2
import numpy as np

from ayarlar import MAKS_KENAR, MIN_ALAN_ORANI, MAKS_ALAN_ORANI, WARP_BOYUT


def kucult(img, maks_kenar=MAKS_KENAR):
    """Uzun kenarı maks_kenar olacak şekilde küçültür. (görüntü, ölçek) döndürür."""
    h, w = img.shape[:2]
    olcek = maks_kenar / max(h, w)
    if olcek >= 1:
        return img, 1.0
    yeni = cv2.resize(img, (int(w * olcek), int(h * olcek)), interpolation=cv2.INTER_AREA)
    return yeni, olcek


def kenar_maskesi(bgr, yontem="canny"):
    """Kart çerçevesini öne çıkaran ikili maske üretir.

    yontem:
      "canny"   -> Gauss bulanıklaştırma + Canny kenar + genişletme
      "adaptif" -> uyarlamalı eşikleme (koyu çerçeve beyaz olur) + morfolojik kapama
    """
    gri = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    gri = cv2.GaussianBlur(gri, (5, 5), 0)
    cekirdek = np.ones((3, 3), np.uint8)
    if yontem == "canny":
        kenar = cv2.Canny(gri, 50, 150)
        return cv2.dilate(kenar, cekirdek, iterations=2)
    if yontem == "adaptif":
        esik = cv2.adaptiveThreshold(gri, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                     cv2.THRESH_BINARY_INV, 51, 10)
        return cv2.morphologyEx(esik, cv2.MORPH_CLOSE, cekirdek, iterations=2)
    raise ValueError(f"Bilinmeyen kenar yöntemi: {yontem}")


def koseleri_sirala(pts):
    """4 köşeyi sol-üst, sağ-üst, sağ-alt, sol-alt sırasına koyar."""
    pts = np.asarray(pts, dtype=np.float32).reshape(4, 2)
    toplam = pts.sum(axis=1)
    fark = np.diff(pts, axis=1).ravel()   # y - x
    return np.array([
        pts[np.argmin(toplam)],   # sol-üst: x+y en küçük
        pts[np.argmin(fark)],     # sağ-üst: y-x en küçük
        pts[np.argmax(toplam)],   # sağ-alt: x+y en büyük
        pts[np.argmax(fark)],     # sol-alt: y-x en büyük
    ], dtype=np.float32)


def _dortgene_indir(kontur):
    """Konturu 4 köşeli çokgene indirmeye çalışır; başaramazsa None."""
    cevre = cv2.arcLength(kontur, True)
    for eps in (0.02, 0.03, 0.04, 0.05):
        yaklasik = cv2.approxPolyDP(kontur, eps * cevre, True)
        if len(yaklasik) == 4 and cv2.isContourConvex(yaklasik):
            return yaklasik.reshape(4, 2)
    # Köşeler yuvarlaksa dışbükey zarf üzerinden tekrar dene
    zarf = cv2.convexHull(kontur)
    cevre = cv2.arcLength(zarf, True)
    for eps in (0.02, 0.04, 0.06):
        yaklasik = cv2.approxPolyDP(zarf, eps * cevre, True)
        if len(yaklasik) == 4:
            return yaklasik.reshape(4, 2)
    return None


def kart_adaylari(maske, en_fazla=5):
    """İkili maskede kart olabilecek kareye yakın dörtgenleri büyükten küçüğe döndürür.

    Kurallar (geometrik): alan oranı sınırlar içinde, 4 köşe, dışbükey,
    en-boy oranı 1.6'dan küçük (perspektifte kare biraz basık görünebilir).
    Dönüş: sıralı 4x2 köşe dizilerinin listesi (boş olabilir).
    """
    adaylar = []
    h, w = maske.shape[:2]
    goruntu_alani = h * w
    konturlar, _ = cv2.findContours(maske, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    konturlar = sorted(konturlar, key=cv2.contourArea, reverse=True)
    for k in konturlar[:30]:
        alan = cv2.contourArea(k)
        oran = alan / goruntu_alani
        if oran < MIN_ALAN_ORANI:
            break
        if oran > MAKS_ALAN_ORANI:
            continue
        dortgen = _dortgene_indir(k)
        if dortgen is None:
            continue
        (_, _), (rw, rh), _ = cv2.minAreaRect(dortgen.astype(np.float32))
        if min(rw, rh) == 0 or max(rw, rh) / min(rw, rh) > 1.6:
            continue
        adaylar.append(koseleri_sirala(dortgen))
        if len(adaylar) >= en_fazla:
            break
    return adaylar


def duzelt(bgr, koseler, boyut=WARP_BOYUT):
    """Homografi ile dörtgeni boyut x boyut kareye dönüştürür."""
    hedef = np.array([[0, 0], [boyut - 1, 0], [boyut - 1, boyut - 1], [0, boyut - 1]],
                     dtype=np.float32)
    H = cv2.getPerspectiveTransform(koseler, hedef)
    return cv2.warpPerspective(bgr, H, (boyut, boyut))


def koyu_maske(bgr):
    """Siyah mürekkebi (çerçeve, ızgara, yön noktası) ayıran ikili maske.

    Basılı siyah, fotoğrafta tam siyah değil koyu GRİ çıkar. Bu yüzden iki koşul birlikte aranır:
      - düşük doygunluk (S < 90): renkli hücreler elenir,
      - parlaklık (V), en parlak bölgenin (beyaz kâğıt) %70'inden az: beyaz elenir.
    Eşik görüntünün kendi parlaklığına göre ölçeklendiği için loş ışıkta da çalışır.
    """
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    s, v = hsv[:, :, 1], hsv[:, :, 2]
    maske = (s < 90) & (v < 0.7 * np.percentile(v, 95))
    return maske.astype(np.uint8) * 255


def cerceveye_oturt(duz):
    """İlk düzeltmede kâğıdın kenarı da yakalanmış olabilir. Düzeltilmiş görüntüde
    siyah çerçeveyi (koyu piksellerin en büyük bağlı bölgesi) bulup içteki köşeleri
    döndürür. Bulamazsa None (ilk düzeltme olduğu gibi kullanılır).
    """
    koyu = koyu_maske(duz)
    koyu = cv2.morphologyEx(koyu, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    # Kâğıdın dışında kalan masa/halı parçaları kenara değer; çerçeve değmez. Kenar şeridini temizle.
    n = duz.shape[0]
    bant = int(0.03 * n)
    koyu[:bant, :] = 0
    koyu[-bant:, :] = 0
    koyu[:, :bant] = 0
    koyu[:, -bant:] = 0
    konturlar, _ = cv2.findContours(koyu, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not konturlar:
        return None
    k = max(konturlar, key=cv2.contourArea)
    if cv2.contourArea(k) < 0.4 * n * n:
        return None
    dortgen = _dortgene_indir(k)
    return koseleri_sirala(dortgen) if dortgen is not None else None


def kart_bul(bgr, kenar_yontemi="canny"):
    """Tam işlem: küçült -> maske -> dörtgen adayları -> düzeltme -> çerçeveye oturtma.

    Dönüş sözlüğü: kucuk (küçültülmüş görüntü), maske, koseler (küçük görüntüde, yoksa None),
    duz (düzeltilmiş kart, yoksa None).
    """
    kucuk, _ = kucult(bgr)
    maske = kenar_maskesi(kucuk, kenar_yontemi)
    hedef = np.array([[0, 0], [WARP_BOYUT - 1, 0], [WARP_BOYUT - 1, WARP_BOYUT - 1],
                      [0, WARP_BOYUT - 1]], dtype=np.float32)
    adaylar = kart_adaylari(maske)
    koseler, duz = None, None
    # İçinde siyah çerçeve bulunan ilk (en büyük) aday kabul edilir; böylece kâğıt kenarı,
    # masa veya desenli arka plandaki büyük dörtgenler elenir.
    for aday in adaylar:
        ilk = duzelt(kucuk, aday)
        ic = cerceveye_oturt(ilk)
        if ic is None:
            continue
        H_ters = cv2.getPerspectiveTransform(hedef, aday)
        koseler = cv2.perspectiveTransform(ic.reshape(-1, 1, 2), H_ters).reshape(4, 2)
        duz = duzelt(kucuk, koseler)
        break
    if duz is None and adaylar:   # hiçbirinde çerçeve yoksa en büyük adayla devam et
        koseler = adaylar[0]
        duz = duzelt(kucuk, koseler)
    return {"kucuk": kucuk, "maske": maske, "koseler": koseler, "duz": duz}
