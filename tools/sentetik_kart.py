"""Kodu gerçek fotoğraflar gelmeden sınamak için sentetik kart fotoğrafı üretir.

Bu görüntüler GERÇEK VERİ YERİNE GEÇMEZ; yalnızca yazılım testi ve ek deney içindir.

    python tools/sentetik_kart.py KSMBYTKMS --cikti data/sample/sentetik_kart.jpg --egim 0.15 --ton 1.0 0.9 0.7
"""

import argparse

import cv2
import numpy as np

RENK_BGR = {"B": (240, 240, 240), "S": (40, 215, 240), "K": (45, 40, 205), "T": (35, 120, 240),
            "Y": (75, 160, 40), "M": (185, 85, 40)}


def kart_ciz(dizi, boyut=600):
    """Elle çizilmiş karta benzeyen düz kart görüntüsü (nokta sol üstte)."""
    img = np.full((boyut, boyut, 3), 245, np.uint8)
    pay, cerceve = 40, 14
    ic = boyut - 2 * pay
    h = ic // 3
    for i, harf in enumerate(dizi):
        r, c = divmod(i, 3)
        cv2.rectangle(img, (pay + c * h, pay + r * h), (pay + (c + 1) * h, pay + (r + 1) * h),
                      RENK_BGR[harf], -1)
    for k in range(1, 3):
        cv2.line(img, (pay + k * h, pay), (pay + k * h, pay + ic), (25, 25, 25), 6)
        cv2.line(img, (pay, pay + k * h), (pay + ic, pay + k * h), (25, 25, 25), 6)
    cv2.rectangle(img, (pay, pay), (pay + ic, pay + ic), (20, 20, 20), cerceve)
    cv2.circle(img, (pay + 45, pay + 45), 22, (20, 20, 20), -1)
    return img


def fotografla(kart, egim=0.1, aci=0, ton=(1, 1, 1), arka_desen=False, tohum=0):
    """Kartı perspektifle bir arka plana yerleştirir, ışık rengi ve gürültü ekler."""
    rng = np.random.default_rng(tohum)
    W, H = 1200, 900
    if arka_desen:
        arka = np.zeros((H, W, 3), np.uint8)
        for y in range(0, H, 60):
            for x in range(0, W, 60):
                arka[y:y + 60, x:x + 60] = (90, 70, 50) if (x + y) // 60 % 2 else (150, 140, 120)
    else:
        arka = np.full((H, W, 3), (95, 110, 125), np.uint8)
    s = kart.shape[0]
    kaynak = np.float32([[0, 0], [s, 0], [s, s], [0, s]])
    m = np.float32([W / 2, H / 2])
    yari = 300
    hedef = np.float32([[-yari, -yari], [yari, -yari], [yari, yari], [-yari, yari]])
    hedef[0, 0] += egim * yari; hedef[1, 0] -= egim * yari   # üst kenar daralır (eğik çekim)
    t = np.deg2rad(aci)
    R = np.float32([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
    hedef = hedef @ R.T + m
    Hm = cv2.getPerspectiveTransform(kaynak, hedef)
    cv2.warpPerspective(kart, Hm, (W, H), dst=arka, borderMode=cv2.BORDER_TRANSPARENT)
    img = cv2.multiply(arka.astype(np.float32), np.float32(ton[::-1]))   # ton: (R, G, B) çarpanı
    img += rng.normal(0, 4, img.shape).astype(np.float32)
    return np.clip(img, 0, 255).astype(np.uint8)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dizi")
    p.add_argument("--cikti", required=True)
    p.add_argument("--egim", type=float, default=0.1)
    p.add_argument("--aci", type=float, default=0)
    p.add_argument("--ton", type=float, nargs=3, default=(1, 1, 1))
    p.add_argument("--desen", action="store_true")
    a = p.parse_args()
    cv2.imwrite(a.cikti, fotografla(kart_ciz(a.dizi), a.egim, a.aci, a.ton, a.desen))


if __name__ == "__main__":
    main()
