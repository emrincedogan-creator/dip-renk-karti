"""Eşikleri elle ayarlamak için yardımcı: geliştirme kümesindeki her hücrenin
HSV ve Lab değerlerini etiketiyle birlikte CSV'ye yazar ve renk başına özet basar.

YALNIZCA geliştirme kümesinde çalıştırın. Çıkan değerlere bakarak src/ayarlar.py
içindeki eşikleri ve referans renkleri elle güncelleyin.

    python src/renk_incele.py
"""

import argparse
import csv
import glob
import os
from collections import defaultdict

import cv2
import numpy as np

from degerlendir import AD_KALIBI, etiketleri_oku
from kart_bul import kart_bul
from yon import yonu_duzelt
from renk import hucre_ornekleri


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--veri", default="data/images")
    p.add_argument("--etiket", default="data/labels.csv")
    p.add_argument("--cikti", default="results/hucre_renkleri_gelistirme.csv")
    a = p.parse_args()

    etiketler = etiketleri_oku(a.etiket)
    satirlar, gruplar = [], defaultdict(list)
    for yol in sorted(glob.glob(os.path.join(a.veri, "*"))):
        m = AD_KALIBI.search(os.path.basename(yol))
        if not m:
            continue
        kart = m.group(1).zfill(2)
        if kart not in etiketler or etiketler[kart][1] != "gelistirme":
            continue
        s = kart_bul(cv2.imread(yol))
        if s["duz"] is None:
            continue
        donmus, _, _ = yonu_duzelt(s["duz"])
        if donmus is None:
            continue
        ornek = hucre_ornekleri(donmus).astype(np.uint8)
        hsv = cv2.cvtColor(ornek.reshape(1, -1, 3), cv2.COLOR_BGR2HSV)[0]
        lab = cv2.cvtColor(ornek.reshape(1, -1, 3), cv2.COLOR_BGR2LAB)[0]
        for i, harf in enumerate(etiketler[kart][0]):
            b, g, r = (int(x) for x in ornek[i])
            satir = {"dosya": os.path.basename(yol), "hucre": i, "etiket": harf,
                     "R": r, "G": g, "B": b, "H": int(hsv[i][0]), "S": int(hsv[i][1]),
                     "V": int(hsv[i][2]), "L": int(lab[i][0]), "a": int(lab[i][1]),
                     "b": int(lab[i][2])}
            satirlar.append(satir)
            gruplar[harf].append(satir)

    os.makedirs(os.path.dirname(a.cikti), exist_ok=True)
    with open(a.cikti, "w", newline="", encoding="utf-8") as f:
        if satirlar:
            w = csv.DictWriter(f, fieldnames=list(satirlar[0].keys()))
            w.writeheader()
            w.writerows(satirlar)
    print(f"{len(satirlar)} hücre yazıldı: {a.cikti}\n")
    print("Renk | n | H (min-medyan-max) | S medyan | V medyan | RGB medyan")
    for harf in sorted(gruplar):
        g = gruplar[harf]
        H = [x["H"] for x in g]
        print(f"{harf} | {len(g)} | {min(H)}-{int(np.median(H))}-{max(H)} | "
              f"{int(np.median([x['S'] for x in g]))} | {int(np.median([x['V'] for x in g]))} | "
              f"({int(np.median([x['R'] for x in g]))}, {int(np.median([x['G'] for x in g]))}, "
              f"{int(np.median([x['B'] for x in g]))})")


if __name__ == "__main__":
    main()
