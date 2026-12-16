"""Yazıcıdan çıkarılacak 3x3 renkli kartları A4 PDF olarak üretir (vektörel, tam A4 sayfa).

Her sayfada 4 kart (2x2) bulunur. Kart 8x8 cm'dir. Kalın siyah dış çerçeve ve sol üst hücrede
yön noktası vardır. Kart numarası kartın dışında, kesim payında küçük ve gri yazılır.
Her kenarda en az 15 mm boşluk bırakılır; böylece yazıcının basamadığı kenar payına
hiçbir şey denk gelmez ve yazıcı sürücüsü sayfayı küçültmez.
Her sayfanın altında ölçek kontrolü için 50 mm'lik bir çizgi vardır.
Desenler data/labels.csv dosyasından okunur, böylece etiket ile basılan kart her zaman aynıdır.

    python tools/kart_uret.py --etiket data/labels.csv --cikti kartlar_A4.pdf

Kartın tam ölçüsü algoritma için önemli değildir: Homografi kartı her zaman aynı boyuta getirir.
"""

import argparse
import csv

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

# Yazıcıda birbirinden net ayrılan renkler (R, G, B), 0-1 aralığında
RENK = {k: tuple(x / 255 for x in v) for k, v in {
    "B": (255, 255, 255), "S": (255, 222, 0), "K": (215, 25, 30), "T": (255, 135, 0),
    "Y": (0, 150, 70), "M": (0, 75, 200)}.items()}

KENAR = 80 * mm          # kart kenarı
CERCEVE = 4 * mm         # dış çerçeve kalınlığı
CIZGI = 1 * mm           # iç ızgara çizgisi kalınlığı
NOKTA_CAP = 8 * mm       # yön noktası çapı
KESIM_PAYI = 6 * mm      # kesim kılavuzunun karttan uzaklığı
BOSLUK = 20 * mm         # kartlar arası boşluk


def kart_ciz(c, x0, y0, dizi, numara):
    """Sol ALT köşesi (x0, y0) olan kartı çizer. (PDF'te y ekseni yukarı doğrudur.)"""
    hucre = KENAR / 3
    # Kesim kılavuzu: açık gri kesikli kare
    c.setStrokeColorRGB(0.7, 0.7, 0.7)
    c.setLineWidth(0.6)
    c.setDash(3, 3)
    c.rect(x0 - KESIM_PAYI, y0 - KESIM_PAYI, KENAR + 2 * KESIM_PAYI, KENAR + 2 * KESIM_PAYI)
    c.setDash()
    # Hücreler: dizi satır satır, üst satırdan başlayarak
    for i, harf in enumerate(dizi):
        r, s = divmod(i, 3)
        c.setFillColorRGB(*RENK[harf])
        c.rect(x0 + s * hucre, y0 + KENAR - (r + 1) * hucre, hucre, hucre, stroke=0, fill=1)
    c.setFillColorRGB(0, 0, 0)
    # İç ızgara çizgileri
    for k in (1, 2):
        c.rect(x0 + k * hucre - CIZGI / 2, y0, CIZGI, KENAR, stroke=0, fill=1)
        c.rect(x0, y0 + k * hucre - CIZGI / 2, KENAR, CIZGI, stroke=0, fill=1)
    # Dış çerçeve (kartın içine doğru)
    c.rect(x0, y0, KENAR, CERCEVE, stroke=0, fill=1)
    c.rect(x0, y0 + KENAR - CERCEVE, KENAR, CERCEVE, stroke=0, fill=1)
    c.rect(x0, y0, CERCEVE, KENAR, stroke=0, fill=1)
    c.rect(x0 + KENAR - CERCEVE, y0, CERCEVE, KENAR, stroke=0, fill=1)
    # Yön noktası: sol üst hücrenin köşesinde
    c.circle(x0 + CERCEVE + 6 * mm, y0 + KENAR - CERCEVE - 6 * mm, NOKTA_CAP / 2, stroke=0, fill=1)
    # Numara: kesim payının sol alt köşesinde, kartın dışında
    c.setFillColorRGB(0.6, 0.6, 0.6)
    c.setFont("Helvetica", 7)
    c.drawString(x0 - KESIM_PAYI + 1 * mm, y0 - KESIM_PAYI + 1.2 * mm, f"kart {numara}")


def olcek_cizgisi(c, sayfa_no, sayfa_sayisi):
    """Sayfanın altına 50 mm'lik kontrol çizgisi ve not yazar."""
    x, y = 20 * mm, 22 * mm
    c.setFillColorRGB(0, 0, 0)
    c.setStrokeColorRGB(0, 0, 0)
    c.setLineWidth(1)
    c.line(x, y, x + 50 * mm, y)
    for t in (0, 10, 20, 30, 40, 50):
        c.line(x + t * mm, y - 2 * mm, x + t * mm, y + 2 * mm)
    c.setFont("Helvetica", 8)
    c.drawString(x, y - 6 * mm, "Olcek kontrolu: bu cizgi 50 mm olmali. Yazdirirken olcek: Gercek boyut / %100.")
    c.drawRightString(A4[0] - 20 * mm, y - 6 * mm, f"Sayfa {sayfa_no}/{sayfa_sayisi}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--etiket", default="data/labels.csv")
    p.add_argument("--cikti", default="kartlar_A4.pdf")
    a = p.parse_args()

    with open(a.etiket, encoding="utf-8") as f:
        kartlar = [(s["kart"].zfill(2), s["renkler"].strip().upper()) for s in csv.DictReader(f)]

    W, H = A4
    toplam = 2 * KENAR + BOSLUK
    sol = (W - toplam) / 2
    alt = (H - toplam) / 2 + 10 * mm        # ölçek çizgisine yer açmak için biraz yukarı
    konumlar = [(sol, alt + KENAR + BOSLUK), (sol + KENAR + BOSLUK, alt + KENAR + BOSLUK),
                (sol, alt), (sol + KENAR + BOSLUK, alt)]

    c = canvas.Canvas(a.cikti, pagesize=A4)
    c.setTitle("3x3 renkli kartlar")
    sayfa_sayisi = (len(kartlar) + 3) // 4
    for sayfa in range(sayfa_sayisi):
        for (numara, dizi), (x, y) in zip(kartlar[sayfa * 4:sayfa * 4 + 4], konumlar):
            kart_ciz(c, x, y, dizi, numara)
        olcek_cizgisi(c, sayfa + 1, sayfa_sayisi)
        c.showPage()
    c.save()
    print(f"{len(kartlar)} kart, {sayfa_sayisi} sayfa: {a.cikti}")


if __name__ == "__main__":
    main()
