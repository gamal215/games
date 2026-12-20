# -*- coding: utf-8 -*-
"""أغلفة المتجر: قالب واحد، خط واحد، بالِت واحد — رسم لكل لعبة مش سكرين شوت."""
import os, math, glob, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

B = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 675
INK1 = (12, 14, 18)
INK2 = (21, 24, 30)
SAND = (224, 189, 133)
PAPER = (243, 237, 226)
DIM = (150, 145, 135)


def F(name, size):
    return ImageFont.truetype(os.path.join(B, "fonts", name), size)


def bg(accent):
    im = Image.new("RGB", (W, H), INK1)
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        c = tuple(int(INK1[i] + (INK2[i] - INK1[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    # هالة لون اللعبة
    glow = Image.new("RGB", (W, H), INK1)
    g = ImageDraw.Draw(glow)
    for r in range(420, 0, -8):
        a = (420 - r) / 420
        c = tuple(int(INK1[i] + (accent[i] - INK1[i]) * a * 0.55) for i in range(3))
        g.ellipse([760 - r, 300 - r * 0.85, 760 + r, 300 + r * 0.85], fill=c)
    glow = glow.filter(ImageFilter.GaussianBlur(26))
    im = Image.blend(im, glow, 0.85)
    return im


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def motif(kind, d, cx, cy, s, accent):
    a, a2, a3 = accent, shade(accent, 0.62), shade(accent, 0.35)
    if kind == "city":
        d.ellipse([cx + 40, cy - 190, cx + 130, cy - 100], fill=SAND)
        for i, (dx, w, h) in enumerate([(-230, 90, 150), (-140, 70, 230), (-70, 80, 180), (10, 60, 260),
                                       (70, 95, 140), (165, 65, 200), (230, 80, 120)]):
            x0 = cx + dx
            d.rectangle([x0, cy + 150 - h, x0 + w, cy + 150], fill=shade(a3, 0.9) if i % 2 else a3)
            for wy in range(int(cy + 150 - h) + 14, cy + 140, 34):
                for wx in range(int(x0) + 12, int(x0 + w) - 12, 26):
                    d.rectangle([wx, wy, wx + 7, wy + 11], fill=SAND if (wx + wy) % 3 else a2)
    elif kind == "dunes":
        d.ellipse([cx - 60, cy - 250, cx + 150, cy - 40], fill=shade(SAND, 0.85))
        d.polygon([(cx - 300, cy + 150), (cx - 90, cy - 30), (cx + 130, cy + 150)], fill=a3)
        d.polygon([(cx - 40, cy + 150), (cx + 190, cy + 10), (cx + 330, cy + 150)], fill=a2)
        d.polygon([(cx - 330, cy + 150), (cx + 20, cy + 40), (cx + 340, cy + 150)], fill=shade(a3, 0.7))
        # تنين مبسّط
        d.polygon([(cx + 90, cy - 120), (cx + 210, cy - 175), (cx + 165, cy - 95)], fill=shade(a, 0.5))
        d.polygon([(cx + 90, cy - 120), (cx + 30, cy - 190), (cx + 40, cy - 90)], fill=shade(a, 0.5))
        d.ellipse([cx + 55, cy - 130, cx + 115, cy - 100], fill=shade(a, 0.5))
    elif kind == "plots":
        cols = [(a, 0.9), (a2, 1.0), (SAND, 0.55), (a3, 1.0)]
        for i in range(4):
            for j in range(3):
                x = cx - 200 + i * 105
                y = cy - 120 + j * 105
                c, k = cols[(i + j) % 4]
                d.rounded_rectangle([x, y, x + 88, y + 88], radius=12, fill=shade(c, k))
                if (i + j) % 3 == 0:
                    d.rectangle([x + 30, y + 24, x + 58, y + 64], fill=shade(INK1, 1.6))
                    d.polygon([(x + 24, y + 26), (x + 44, y + 6), (x + 64, y + 26)], fill=shade(INK1, 1.6))
    elif kind == "oud":
        d.ellipse([cx - 190, cy - 60, cx + 10, cy + 140], fill=shade(a, 0.85))
        d.ellipse([cx - 120, cy - 20, cx - 40, cy + 60], fill=shade(INK1, 1.5))
        d.line([(cx - 20, cy + 40), (cx + 230, cy - 150)], fill=SAND, width=9)
        d.ellipse([cx + 215, cy - 175, cx + 265, cy - 125], fill=SAND)
        for k in range(4):
            d.arc([cx - 60 - k * 40, cy - 190 - k * 40, cx + 260 + k * 40, cy + 200 + k * 40], 200, 340,
                  fill=shade(a2, 0.8), width=3)
    elif kind == "waves":
        for k in range(4):
            y = cy + 20 + k * 46
            d.arc([cx - 300, y - 40, cx + 60, y + 40], 180, 360, fill=shade(a, 0.55 + k * 0.1), width=8)
            d.arc([cx + 40, y - 40, cx + 400, y + 40], 180, 360, fill=shade(a, 0.5 + k * 0.1), width=8)
        d.rectangle([cx + 60, cy - 200, cx + 110, cy + 40], fill=shade(SAND, 0.75))
        d.rectangle([cx + 40, cy - 220, cx + 130, cy - 190], fill=shade(SAND, 0.85))
        d.polygon([(cx + 110, cy - 200), (cx + 150, cy - 185), (cx + 110, cy - 170)], fill=shade(SAND, 0.7))
    elif kind == "paper":
        for k, (dx, dy, c) in enumerate([(-190, -130, shade(SAND, 0.55)), (-120, -60, shade(SAND, 0.75)),
                                         (-50, 10, SAND)]):
            d.polygon([(cx + dx, cy + dy), (cx + dx + 260, cy + dy - 30),
                       (cx + dx + 300, cy + dy + 130), (cx + dx + 40, cy + dy + 160)], fill=c)
            for ln in range(3):
                d.line([(cx + dx + 40, cy + dy + 40 + ln * 26), (cx + dx + 240, cy + dy + 18 + ln * 26)],
                       fill=shade(INK1, 1.4), width=3)
        d.ellipse([cx + 210, cy - 210, cx + 330, cy - 90], outline=(170, 70, 55), width=7)
        d.text((cx + 236, cy - 176), "1956", font=F("Tajawal-Bold.ttf", 34), fill=(170, 70, 55))
    elif kind == "obelisk":
        d.ellipse([cx + 60, cy - 230, cx + 300, cy + 10], fill=shade(SAND, 0.8))
        for dx, hh, k in [(-220, 200, 0.55), (-60, 300, 0.8), (110, 240, 0.65)]:
            d.polygon([(cx + dx, cy + 160), (cx + dx + 46, cy + 160), (cx + dx + 34, cy + 160 - hh),
                       (cx + dx + 12, cy + 160 - hh)], fill=shade(INK1, 1.9))
            d.polygon([(cx + dx + 12, cy + 160 - hh), (cx + dx + 34, cy + 160 - hh),
                       (cx + dx + 23, cy + 178 - hh)], fill=shade(SAND, k))
    elif kind == "torii":
        d.rectangle([cx - 190, cy - 150, cx + 190, cy - 120], fill=a)
        d.rectangle([cx - 160, cy - 100, cx + 160, cy - 80], fill=a)
        d.rectangle([cx - 130, cy - 150, cx - 105, cy + 160], fill=shade(a, 0.85))
        d.rectangle([cx + 105, cy - 150, cx + 130, cy + 160], fill=shade(a, 0.85))
        for (dx, dy) in [(-240, -190), (-60, -230), (140, -200), (250, -120), (-280, -60), (200, -260)]:
            d.ellipse([cx + dx, cy + dy, cx + dx + 16, cy + dy + 16], fill=shade(SAND, 0.9))
    elif kind == "swords":
        d.ellipse([cx - 210, cy - 210, cx + 210, cy + 210], outline=shade(a, 0.7), width=6)
        d.line([(cx - 170, cy + 150), (cx + 150, cy - 170)], fill=SAND, width=12)
        d.line([(cx + 170, cy + 150), (cx - 150, cy - 170)], fill=shade(SAND, 0.7), width=12)
        d.line([(cx - 60, cy - 60), (cx + 60, cy + 60)], fill=shade(INK1, 2.2), width=14)
    elif kind == "fort":
        d.rectangle([cx - 260, cy - 40, cx + 260, cy + 160], fill=shade(a, 0.75))
        for i in range(7):
            d.rectangle([cx - 260 + i * 76, cy - 90, cx - 260 + i * 76 + 46, cy - 30], fill=shade(a, 0.75))
        d.rounded_rectangle([cx - 70, cy + 20, cx + 70, cy + 160], radius=70, fill=shade(INK1, 1.7))
        d.polygon([(cx - 40, cy - 60), (cx + 40, cy - 60), (cx + 20, cy - 20), (cx - 20, cy - 20)], fill=SAND)
    elif kind == "ring":
        d.ellipse([cx - 220, cy - 190, cx + 220, cy + 190], outline=a, width=14)
        d.ellipse([cx - 190, cy - 160, cx + 190, cy + 160], outline=shade(a, 0.5), width=5)
        for dx, k in [(-110, 1.0), (0, 0.8), (110, 0.65)]:
            d.ellipse([cx + dx - 22, cy - 90, cx + dx + 22, cy - 46], fill=shade(SAND, k))
            d.line([(cx + dx, cy - 46), (cx + dx, cy + 40)], fill=shade(SAND, k), width=10)
            d.line([(cx + dx, cy - 20), (cx + dx - 34, cy + 20)], fill=shade(SAND, k), width=8)
            d.line([(cx + dx, cy - 20), (cx + dx + 34, cy + 20)], fill=shade(SAND, k), width=8)
            d.line([(cx + dx, cy + 40), (cx + dx - 26, cy + 96)], fill=shade(SAND, k), width=8)
            d.line([(cx + dx, cy + 40), (cx + dx + 26, cy + 96)], fill=shade(SAND, k), width=8)
    elif kind == "baskets":
        for k, dx in enumerate([-200, 0, 200]):
            d.arc([cx + dx - 110, cy - 40, cx + dx + 110, cy + 180], 0, 180, fill=shade(a, 0.9 - k * 0.15), width=10)
            d.rounded_rectangle([cx + dx - 110, cy + 30, cx + dx + 110, cy + 150], radius=10, fill=shade(a, 0.55))
            for j in range(3):
                d.ellipse([cx + dx - 60 + j * 40, cy - 60, cx + dx - 30 + j * 40, cy - 30], fill=SAND)
    elif kind == "pond":
        d.ellipse([cx - 120, cy - 60, cx + 120, cy + 100], fill=shade(a, 0.9))
        for k in range(3):
            d.arc([cx - 90 - k * 14, cy - 40 - k * 10, cx + 90 + k * 14, cy + 80 + k * 10], 200, 340,
                  fill=shade(SAND, 0.6), width=3)
        for dx, dy in [(-230, -160), (110, -190), (-210, 100), (140, 60)]:
            d.rectangle([cx + dx, cy + dy, cx + dx + 90, cy + dy + 70], fill=shade(SAND, 0.55))
            d.polygon([(cx + dx - 12, cy + dy), (cx + dx + 45, cy + dy - 46), (cx + dx + 102, cy + dy)],
                      fill=shade(a, 0.8))
    elif kind == "fish":
        d.ellipse([cx - 150, cy - 80, cx + 120, cy + 90], fill=a)
        d.polygon([(cx + 110, cy + 5), (cx + 240, cy - 70), (cx + 240, cy + 80)], fill=shade(a, 0.75))
        d.ellipse([cx - 110, cy - 40, cx - 80, cy - 10], fill=shade(INK1, 1.7))
        for k in range(3):
            d.arc([cx - 260, cy + 110 + k * 34, cx + 40, cy + 190 + k * 34], 180, 360, fill=shade(SAND, 0.5), width=5)
            d.arc([cx + 60, cy + 110 + k * 34, cx + 340, cy + 190 + k * 34], 180, 360, fill=shade(SAND, 0.5), width=5)
    elif kind == "splat":
        pts = [(0, -120), (60, -90), (130, -110), (110, -30), (180, 10), (110, 50), (140, 120),
               (50, 100), (0, 150), (-60, 90), (-140, 110), (-120, 30), (-190, -10), (-110, -60), (-130, -130), (-50, -100)]
        d.polygon([(cx + x, cy + y) for x, y in pts], fill=a)
        for dx, dy, r in [(230, -150, 18), (260, -60, 10), (-250, 120, 14), (-230, -170, 9), (200, 140, 12)]:
            d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r], fill=shade(a, 0.8))
    elif kind == "roofs":
        d.ellipse([cx + 120, cy - 230, cx + 260, cy - 90], fill=shade(SAND, 0.85))
        base = cy + 170
        for i, (dx, w, h) in enumerate([(-280, 150, 90), (-140, 170, 150), (20, 150, 110), (160, 170, 190)]):
            d.rectangle([cx + dx, base - h, cx + dx + w, base], fill=shade(INK1, 2.0 - i * 0.15))
            d.rectangle([cx + dx - 8, base - h - 10, cx + dx + w + 8, base - h], fill=shade(a, 0.7))
            d.rectangle([cx + dx + w // 2 - 14, base - h + 30, cx + dx + w // 2 + 14, base - h + 66], fill=shade(SAND, 0.6))
    elif kind == "shards":
        for (dx, dy, sz, k) in [(-160, -60, 70, 0.95), (40, -140, 56, 0.8), (120, 40, 84, 1.0), (-40, 90, 46, 0.7)]:
            d.polygon([(cx + dx, cy + dy - sz), (cx + dx + sz * 0.6, cy + dy), (cx + dx, cy + dy + sz),
                       (cx + dx - sz * 0.6, cy + dy)], fill=shade(a, k))
        d.ellipse([cx - 260, cy + 120, cx + 260, cy + 240], outline=shade(a, 0.4), width=4)
    elif kind == "guardian":
        d.ellipse([cx + 100, cy - 240, cx + 320, cy - 20], fill=shade(SAND, 0.75))
        d.polygon([(cx - 40, cy + 180), (cx + 60, cy + 180), (cx + 40, cy - 180), (cx - 20, cy - 180)],
                  fill=shade(INK1, 2.1))
        d.polygon([(cx - 20, cy - 180), (cx + 40, cy - 180), (cx + 10, cy - 230)], fill=SAND)
        d.ellipse([cx - 210, cy + 60, cx - 160, cy + 110], fill=shade(SAND, 0.8))
        d.line([(cx - 185, cy + 110), (cx - 185, cy + 190)], fill=shade(SAND, 0.8), width=12)
        d.line([(cx - 235, cy + 130), (cx - 135, cy + 130)], fill=shade(SAND, 0.8), width=7)
    elif kind == "book":
        d.polygon([(cx - 220, cy - 120), (cx + 20, cy - 150), (cx + 20, cy + 150), (cx - 220, cy + 120)],
                  fill=shade(a, 0.8))
        d.polygon([(cx + 20, cy - 150), (cx + 230, cy - 110), (cx + 230, cy + 120), (cx + 20, cy + 150)],
                  fill=shade(a, 0.55))
        d.line([(cx + 20, cy - 150), (cx + 20, cy + 150)], fill=shade(INK1, 1.6), width=6)
        for k in range(4):
            d.line([(cx - 180, cy - 70 + k * 40), (cx - 30, cy - 84 + k * 40)], fill=shade(SAND, 0.5), width=3)
        d.ellipse([cx + 120, cy - 40, cx + 200, cy + 40], outline=SAND, width=6)
    elif kind == "neon":
        for i, dx in enumerate([-230, -120, -10, 100, 210]):
            h = [190, 300, 240, 330, 200][i]
            d.rectangle([cx + dx, cy + 170 - h, cx + dx + 52, cy + 170], fill=shade(a, 0.35 + i * 0.12))
        for k in range(26):
            x = cx - 280 + (k * 47) % 560
            y = cy - 220 + (k * 83) % 400
            d.line([(x, y), (x - 16, y + 46)], fill=shade(SAND, 0.35), width=2)
    elif kind == "water":
        for k in range(5):
            r = 40 + k * 46
            d.arc([cx - r * 1.8, cy - r * 0.5, cx + r * 1.8, cy + r * 0.9], 200, 340,
                  fill=shade(a, 0.75 - k * 0.1), width=4)
        d.ellipse([cx - 16, cy - 60, cx + 16, cy - 28], fill=SAND)
        d.ellipse([cx - 34, cy - 78, cx + 34, cy - 10], outline=shade(SAND, 0.4), width=3)


MOTIF = {
    "suhail": ("city", (94, 74, 120)),
    "zill": ("dunes", (196, 106, 60)),
    "hitta": ("plots", (111, 125, 82)),
    "tarab": ("oud", (176, 132, 62)),
    "thonis": ("waves", (60, 116, 140)),
    "masarat": ("paper", (150, 96, 60)),
    "myth": ("obelisk", (140, 96, 66)),
    "sakura-sky": ("torii", (186, 92, 108)),
    "nizal": ("swords", (150, 76, 96)),
    "hisn-al-raml": ("fort", (168, 126, 70)),
    "khenaqa": ("ring", (86, 120, 150)),
    "souq": ("baskets", (120, 140, 80)),
    "birka": ("pond", (62, 122, 116)),
    "fish": ("fish", (64, 124, 150)),
    "ink-range": ("splat", (130, 92, 140)),
    "bla-leil": ("roofs", (96, 96, 140)),
    "mada": ("shards", (110, 110, 170)),
    "hares-almasalla": ("guardian", (176, 140, 82)),
    "dusk-slice": ("book", (120, 96, 70)),
    "neon-rain": ("neon", (110, 90, 170)),
    "ghabash": ("water", (70, 130, 120)),
}


def make(slug, name, sub, accent):
    kind = MOTIF.get(slug, ("city", accent))[0]
    acc = MOTIF.get(slug, (None, accent))[1]
    im = bg(acc)
    d = ImageDraw.Draw(im)
    motif(kind, d, 760, 300, 1.0, acc)
    # تلاشي سفلي ناعم بدل شريط قاطع
    band = Image.new("L", (1, H), 0)
    for y in range(H):
        t = max(0.0, (y - 330) / (H - 330))
        band.putpixel((0, y), int(252 * (t ** 1.35)))
    band = band.resize((W, H))
    im = Image.composite(Image.new("RGB", (W, H), (6, 7, 9)), im, band)
    d = ImageDraw.Draw(im)
    d.rectangle([54, 470, 60, 546], fill=SAND)
    ft = F("Tajawal-Black.ttf", 66)
    d.text((78, 452), name, font=ft, fill=PAPER, direction="rtl", language="ar")
    fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
    x = 80
    for ch in sub.upper():
        d.text((x, 556), ch, font=fs, fill=shade(SAND, 0.85))
        x += d.textlength(ch, font=fs) + 3.4
    fb = F("Tajawal-Bold.ttf", 19)
    d.text((54, 46), "دُكّان", font=fb, fill=SAND, direction="rtl", language="ar")
    fc = F("Tajawal-Regular.ttf", 17)
    right = W - 54
    phrase = "© جمال أيمن"
    pw = d.textlength(phrase, font=fc, direction="rtl", language="ar")
    d.text((right - pw, H - 52), phrase, font=fc, fill=DIM, direction="rtl", language="ar")
    year = "٢٠٢٦"
    yw = d.textlength(year, font=fc, direction="ltr", language="ar")
    d.text((right - pw - yw - 9, H - 52), year, font=fc, fill=DIM, direction="ltr", language="ar")
    return im


def main():
    out = os.path.join(B, "covers")
    os.makedirs(out, exist_ok=True)
    os.makedirs(os.path.join(B, "og"), exist_ok=True)
    for p in sorted(glob.glob(os.path.join(B, "data/games/*.json"))):
        g = json.load(open(p, encoding="utf-8"))
        slug = g["slug"]
        accent = MOTIF.get(slug, ("city", (150, 120, 80)))[1]
        im = make(slug, g["ar"]["name"], g["en"]["name"], accent)
        im.save(os.path.join(out, slug + ".webp"), "WEBP", quality=84, method=6)
        im.save(os.path.join(B, "og", slug + ".jpg"), "JPEG", quality=82, optimize=True)
        print(slug, os.path.getsize(os.path.join(out, slug + ".webp")) // 1024, "KB")


if __name__ == "__main__":
    main()
