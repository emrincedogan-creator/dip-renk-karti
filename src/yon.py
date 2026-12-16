"""Yön işaretini (sol üst hücredeki siyah nokta) bulup kartı doğru yöne çevirme."""

import cv2
import numpy as np

from kart_bul import koyu_maske
from ayarlar import YON_PENCERE, YON_MIN_SKOR, YON_MIN_FARK_ORANI


def kose_skorlari(duz):
    """Dört köşe penceresindeki koyu piksel oranını döndürür.

    Sıra: [sol-üst, sağ-üst, sağ-alt, sol-alt]. Siyah piksel tanımı kart_bul.koyu_maske
    ile aynıdır (düşük doygunluk + kâğıda göre koyu); renkli hücreler sayılmaz.
    """
    koyu = koyu_maske(duz)
    n = duz.shape[0]
    a, b = int(YON_PENCERE[0] * n), int(YON_PENCERE[1] * n)
    pencereler = [
        koyu[a:b, a:b],              # sol-üst
        koyu[a:b, n - b:n - a],      # sağ-üst
        koyu[n - b:n - a, n - b:n - a],  # sağ-alt
        koyu[n - b:n - a, a:b],      # sol-alt
    ]
    return [float(np.mean(p > 0)) for p in pencereler]


def yonu_duzelt(duz):
    """Noktayı sol üste getirecek şekilde kartı döndürür.

    Dönüş: (döndürülmüş kart veya None, köşe indeksi veya None, skorlar).
    None: nokta bulunamadı ya da iki köşe birbirine çok yakın skorlu (belirsiz yön).
    """
    skorlar = kose_skorlari(duz)
    sirali = sorted(skorlar, reverse=True)
    en_iyi = int(np.argmax(skorlar))
    if sirali[0] < YON_MIN_SKOR:
        return None, None, skorlar
    if sirali[1] > 0 and sirali[0] / sirali[1] < YON_MIN_FARK_ORANI:
        return None, None, skorlar
    # np.rot90(k=1) saat yönünün tersine çevirir: sağ-üst -> sol-üst.
    donmus = np.rot90(duz, k=en_iyi).copy()
    return donmus, en_iyi, skorlar
