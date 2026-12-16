"""Düzeltilmiş karttaki 9 hücrenin rengini okuma.

İki yöntem karşılaştırılır:
  A) "hsv": HSV uzayında elle belirlenmiş ton/doygunluk eşikleri
  B) "lab": Lab uzayında elle belirlenmiş referans renklere en yakın uzaklık
Ek olarak isteğe bağlı beyaz dengesi (renk kalibrasyonu) uygulanabilir.
"""

import cv2
import numpy as np

import ayarlar as A


def hucre_ornekleri(duz):
    """Her hücrenin ortasındaki karenin medyan BGR rengini döndürür (9x3, satır satır)."""
    n = duz.shape[0]
    h = n // 3
    yari = int(h * A.ORNEK_ORANI / 2)
    ornekler = []
    for satir in range(3):
        for sutun in range(3):
            cy, cx = satir * h + h // 2, sutun * h + h // 2
            parca = duz[cy - yari:cy + yari, cx - yari:cx + yari].reshape(-1, 3)
            ornekler.append(np.median(parca, axis=0))
    return np.array(ornekler, dtype=np.float32)


def beyaz_dengesi(ornekler):
    """Hücre örneklerinden beyaz referansı kestirip renk kanallarını ölçekler.

    1) Parlak ve doygunluğu düşük bir hücre varsa (büyük olasılıkla beyaz kâğıt) o referans alınır.
    2) Yoksa "white patch" yaklaşımı: her kanalın en parlak değeri beyaz kabul edilir.
    Dönüş: (düzeltilmiş örnekler, kullanılan yöntem adı)
    """
    hsv = cv2.cvtColor(ornekler.reshape(1, -1, 3).astype(np.uint8), cv2.COLOR_BGR2HSV)[0]
    s, v = hsv[:, 1].astype(float), hsv[:, 2].astype(float)
    adaylar = np.where((s < 70) & (v >= np.median(v)))[0]
    if len(adaylar) > 0:
        ref = ornekler[adaylar[np.argmax(v[adaylar])]]
        yontem = "beyaz-hucre"
    else:
        ref = ornekler.max(axis=0)
        yontem = "white-patch"
    ref = np.maximum(ref, 1.0)
    hedef = ref.mean()   # parlaklığı koru, yalnız renk sapmasını düzelt
    duzeltilmis = np.clip(ornekler * (hedef / ref), 0, 255)
    return duzeltilmis.astype(np.float32), yontem


def _hsv_sinifla(bgr):
    hsv = cv2.cvtColor(np.uint8([[bgr]]), cv2.COLOR_BGR2HSV)[0, 0]
    h, s, v = int(hsv[0]), int(hsv[1]), int(hsv[2])
    if s < A.HSV_BEYAZ_MAKS_S and v > A.HSV_BEYAZ_MIN_V:
        return "B"
    for harf, alt, ust in A.HSV_TON_ARALIKLARI:
        if alt <= h < ust:
            return harf
    return A.BILINMEYEN


def _rgb_to_lab(rgb):
    bgr = np.uint8([[rgb[::-1]]])
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)


_LAB_REFERANS = {h: _rgb_to_lab(rgb) for h, rgb in A.LAB_REFERANS_RGB.items()}


def _lab_sinifla(bgr):
    lab = cv2.cvtColor(np.uint8([[bgr]]), cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)
    agirlik = np.array([A.LAB_L_AGIRLIGI, 1.0, 1.0], dtype=np.float32)
    en_iyi, en_kucuk = A.BILINMEYEN, 1e9
    for harf, ref in _LAB_REFERANS.items():
        d = float(np.linalg.norm((lab - ref) * agirlik))
        if d < en_kucuk:
            en_iyi, en_kucuk = harf, d
    return en_iyi if en_kucuk <= A.LAB_MAKS_UZAKLIK else A.BILINMEYEN


def renkleri_oku(duz, yontem="hsv", denge=False):
    """9 hücrenin rengini harf dizisi olarak döndürür, ör. 'KSMBYTKMS'.

    yontem: "hsv" veya "lab"; denge: beyaz dengesi uygulansın mı.
    """
    ornekler = hucre_ornekleri(duz)
    if denge:
        ornekler, _ = beyaz_dengesi(ornekler)
    siniflayici = {"hsv": _hsv_sinifla, "lab": _lab_sinifla}[yontem]
    return "".join(siniflayici(o.astype(np.uint8)) for o in ornekler)
