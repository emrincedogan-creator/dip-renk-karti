"""Bir veri kümesinde (geliştirme veya test) yöntem kombinasyonlarını ölçer.

Dosya adı kuralı: data/images/kart03_k5.jpg  -> kart 03, koşul 5
Etiket dosyası:   data/labels.csv  (kart,renkler,kume)  ör. 03,KSMBYTKMS,gelistirme

Örnek:
    python src/degerlendir.py --kume gelistirme              # 8 kombinasyonun hepsi
    python src/degerlendir.py --kume test --kenar canny --renk lab --denge
"""

import argparse
import csv
import glob
import itertools
import os
import re
from collections import defaultdict

from oku import oku

KOSULLAR = {
    "1": "düz, tavan ışığı",
    "2": "düz, lamba",
    "3": "eğik, tavan ışığı",
    "4": "eğik, lamba",
    "5": "loş ışık",
    "6": "desenli arka plan",
}
AD_KALIBI = re.compile(r"kart(\d+)_k(\d+)\.(jpe?g|png)$", re.IGNORECASE)


def etiketleri_oku(yol):
    etiketler = {}
    with open(yol, encoding="utf-8") as f:
        for satir in csv.DictReader(f):
            etiketler[satir["kart"].zfill(2)] = (satir["renkler"].strip().upper(),
                                                 satir["kume"].strip())
    return etiketler


def calistir(goruntuler, etiketler, kume, kenar, renk, denge, hata_klasoru=None):
    """Seçilen kümede tek bir kombinasyonu çalıştırır; satır listesi döndürür."""
    satirlar = []
    for yol in goruntuler:
        m = AD_KALIBI.search(os.path.basename(yol))
        if not m:
            continue
        kart, kosul = m.group(1).zfill(2), m.group(2)
        if kart not in etiketler or etiketler[kart][1] != kume:
            continue
        dogru = etiketler[kart][0]
        durum, tahmin = oku(yol, kenar, renk, denge)
        dogru_hucre = sum(a == b for a, b in zip(tahmin, dogru)) if tahmin else 0
        satirlar.append({
            "dosya": os.path.basename(yol), "kart": kart, "kosul": kosul, "durum": durum,
            "dogru": dogru, "tahmin": tahmin or "", "dogru_hucre": dogru_hucre,
            "tam_dogru": int(dogru_hucre == 9),
        })
        if hata_klasoru and dogru_hucre < 9:
            oku(yol, kenar, renk, denge, cikti=hata_klasoru)
    return satirlar


def ozetle(satirlar):
    n = len(satirlar)
    if n == 0:
        return {"n": 0, "hucre": 0.0, "tam": 0.0, "kart_yok": 0, "yon_belirsiz": 0}
    return {
        "n": n,
        "hucre": sum(s["dogru_hucre"] for s in satirlar) / (9 * n),
        "tam": sum(s["tam_dogru"] for s in satirlar) / n,
        "kart_yok": sum(s["durum"] == "kart-yok" for s in satirlar),
        "yon_belirsiz": sum(s["durum"] == "yon-belirsiz" for s in satirlar),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--veri", default="data/images")
    p.add_argument("--etiket", default="data/labels.csv")
    p.add_argument("--kume", choices=["gelistirme", "test"], default="gelistirme")
    p.add_argument("--kenar", choices=["canny", "adaptif"])
    p.add_argument("--renk", choices=["hsv", "lab"])
    p.add_argument("--denge", action="store_true")
    p.add_argument("--sonuc", default="results")
    a = p.parse_args()

    goruntuler = sorted(glob.glob(os.path.join(a.veri, "*")))
    etiketler = etiketleri_oku(a.etiket)

    # Yöntem belirtilmemişse 2x2x2 = 8 kombinasyonun hepsini dene
    if a.kenar and a.renk:
        kombinasyonlar = [(a.kenar, a.renk, a.denge)]
    else:
        kombinasyonlar = list(itertools.product(["canny", "adaptif"], ["hsv", "lab"],
                                                [False, True]))

    os.makedirs(a.sonuc, exist_ok=True)
    tablo = ["| Kenar | Renk | Beyaz dengesi | Görüntü | Hücre doğruluğu | Tam doğru oranı "
             "| Kart bulunamadı | Yön belirsiz |",
             "|---|---|---|---|---|---|---|---|"]
    kosul_tablo = []
    for kenar, renk, denge in kombinasyonlar:
        etiket = f"{kenar}_{renk}_{'denge' if denge else 'dengesiz'}"
        hata = os.path.join(a.sonuc, f"hatalar_{a.kume}", etiket)
        satirlar = calistir(goruntuler, etiketler, a.kume, kenar, renk, denge, hata)
        o = ozetle(satirlar)
        tablo.append(f"| {kenar} | {renk} | {'var' if denge else 'yok'} | {o['n']} | "
                     f"{o['hucre']:.3f} | {o['tam']:.3f} | {o['kart_yok']} | {o['yon_belirsiz']} |")
        with open(os.path.join(a.sonuc, f"sonuclar_{a.kume}_{etiket}.csv"), "w",
                  newline="", encoding="utf-8") as f:
            if satirlar:
                w = csv.DictWriter(f, fieldnames=list(satirlar[0].keys()))
                w.writeheader()
                w.writerows(satirlar)
        # Koşul bazında kırılım
        gruplar = defaultdict(list)
        for s in satirlar:
            gruplar[s["kosul"]].append(s)
        kosul_tablo.append(f"\n**{etiket}**\n\n| Koşul | Görüntü | Hücre doğruluğu | Tam doğru oranı |\n|---|---|---|---|")
        for k in sorted(gruplar):
            ok = ozetle(gruplar[k])
            kosul_tablo.append(f"| {k} - {KOSULLAR.get(k, '?')} | {ok['n']} | {ok['hucre']:.3f} | {ok['tam']:.3f} |")

    metin = (f"# Sonuçlar: {a.kume} kümesi\n\n" + "\n".join(tablo) +
             "\n\n## Koşullara göre\n" + "\n".join(kosul_tablo) + "\n")
    with open(os.path.join(a.sonuc, f"ozet_{a.kume}.md"), "w", encoding="utf-8") as f:
        f.write(metin)
    print(metin)


if __name__ == "__main__":
    main()
