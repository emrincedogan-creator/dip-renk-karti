"""Tek bir fotoğrafı okur ve ara işlem çıktılarını kaydeder.

Örnek:
    python src/oku.py data/sample/ornek_kart.jpg --renk lab --denge --cikti results/ornek
"""

import argparse
import os

import cv2
import numpy as np

from kart_bul import kart_bul
from yon import yonu_duzelt
from renk import renkleri_oku

# Çıktı görselinde harflerin gösterim rengi (BGR)
GOSTERIM = {"B": (255, 255, 255), "S": (0, 220, 255), "K": (0, 0, 220), "T": (0, 130, 255),
            "Y": (0, 170, 0), "M": (200, 80, 0), "?": (128, 128, 128)}


def matris_ciz(dizi, boyut=300):
    """Okunan 9 rengi 3x3 renkli tablo olarak çizer."""
    img = np.zeros((boyut, boyut, 3), np.uint8)
    h = boyut // 3
    for i, harf in enumerate(dizi):
        r, c = divmod(i, 3)
        cv2.rectangle(img, (c * h, r * h), (c * h + h - 2, r * h + h - 2), GOSTERIM[harf], -1)
        cv2.putText(img, harf, (c * h + h // 3, r * h + 2 * h // 3), cv2.FONT_HERSHEY_SIMPLEX,
                    1.5, (0, 0, 0), 3)
    return img


def oku(yol, kenar="canny", renk="hsv", denge=False, cikti=None):
    """Fotoğrafı işler. Dönüş: (durum, renk dizisi veya None).

    durum: "tamam", "kart-yok" (dörtgen bulunamadı) veya "yon-belirsiz".
    """
    bgr = cv2.imread(yol)
    if bgr is None:
        raise FileNotFoundError(yol)
    sonuc = kart_bul(bgr, kenar)
    durum, dizi, donmus = "tamam", None, None
    if sonuc["duz"] is None:
        durum = "kart-yok"
    else:
        donmus, _, _ = yonu_duzelt(sonuc["duz"])
        if donmus is None:
            durum = "yon-belirsiz"
        else:
            dizi = renkleri_oku(donmus, renk, denge)

    if cikti:
        os.makedirs(cikti, exist_ok=True)
        ad = os.path.splitext(os.path.basename(yol))[0]
        cv2.imwrite(os.path.join(cikti, f"{ad}_1_orijinal.jpg"), sonuc["kucuk"])
        cv2.imwrite(os.path.join(cikti, f"{ad}_2_maske.png"), sonuc["maske"])
        kontur = sonuc["kucuk"].copy()
        if sonuc["koseler"] is not None:
            cv2.polylines(kontur, [sonuc["koseler"].astype(np.int32)], True, (0, 255, 0), 3)
        cv2.imwrite(os.path.join(cikti, f"{ad}_3_kontur.jpg"), kontur)
        if sonuc["duz"] is not None:
            cv2.imwrite(os.path.join(cikti, f"{ad}_4_duzeltilmis.jpg"), sonuc["duz"])
        if donmus is not None:
            cv2.imwrite(os.path.join(cikti, f"{ad}_5_yon.jpg"), donmus)
        if dizi:
            cv2.imwrite(os.path.join(cikti, f"{ad}_6_sonuc.png"), matris_ciz(dizi))
    return durum, dizi


def main():
    p = argparse.ArgumentParser(description="3x3 renkli kartı fotoğraftan okur.")
    p.add_argument("goruntu")
    p.add_argument("--kenar", choices=["canny", "adaptif"], default="canny")
    p.add_argument("--renk", choices=["hsv", "lab"], default="hsv")
    p.add_argument("--denge", action="store_true", help="beyaz dengesi uygula")
    p.add_argument("--cikti", default=None, help="ara görüntülerin kaydedileceği klasör")
    a = p.parse_args()
    durum, dizi = oku(a.goruntu, a.kenar, a.renk, a.denge, a.cikti)
    print("Durum:", durum)
    if dizi:
        for i in range(3):
            print(" ".join(dizi[i * 3:i * 3 + 3]))


if __name__ == "__main__":
    main()
