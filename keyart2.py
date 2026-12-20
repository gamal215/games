# -*- coding: utf-8 -*-
"""نسخة معدّلة من غلافين: عنصر حقيقي من اللعبة + كادر مليان."""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import keyart as K

B = os.path.dirname(os.path.abspath(__file__))
W, H = K.W, K.H
INK = (10, 9, 12)


def grad(top, bottom):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return im


def glow(im, cx, cy, r, color, strength=0.8, sx=1.0, sy=1.0):
    layer = Image.new("RGB", (W, H), (0, 0, 0))
    g = ImageDraw.Draw(layer)
    g.ellipse([cx - r * sx, cy - r * sy, cx + r * sx, cy + r * sy], fill=color)
    layer = layer.filter(ImageFilter.GaussianBlur(r * 0.45))
    return Image.blend(im, Image.blend(im, layer, 1.0), strength * 0.6) if False else Image.composite(
        Image.blend(im, layer, strength), im, layer.convert("L").point(lambda v: int(v * 0.9)))


def overlay_text(im, name, sub):
    d = ImageDraw.Draw(im)
    band = Image.new("L", (1, H), 0)
    for y in range(H):
        t = max(0.0, (y - 360) / (H - 360))
        band.putpixel((0, y), int(248 * (t ** 1.4)))
    band = band.resize((W, H))
    im = Image.composite(Image.new("RGB", (W, H), (6, 6, 8)), im, band)
    d = ImageDraw.Draw(im)
    d.rectangle([54, 470, 60, 546], fill=K.SAND)
    d.text((78, 452), name, font=K.F("Tajawal-Black.ttf", 66), fill=K.PAPER, direction="rtl", language="ar")
    fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
    x = 80
    for ch in sub.upper():
        d.text((x, 556), ch, font=fs, fill=K.shade(K.SAND, 0.85))
        x += d.textlength(ch, font=fs) + 3.4
    d.text((54, 46), "دُكّان", font=K.F("Tajawal-Bold.ttf", 19), fill=K.SAND, direction="rtl", language="ar")
    fc = K.F("Tajawal-Regular.ttf", 17)
    right = W - 54
    phrase = "© جمال أيمن"
    pw = d.textlength(phrase, font=fc, direction="rtl", language="ar")
    d.text((right - pw, H - 52), phrase, font=fc, fill=K.DIM, direction="rtl", language="ar")
    yw = d.textlength("٢٠٢٦", font=fc, direction="ltr", language="ar")
    d.text((right - pw - yw - 9, H - 52), "٢٠٢٦", font=fc, fill=K.DIM, direction="ltr", language="ar")
    return im


def suhail():
    im = grad((26, 18, 34), (46, 26, 30))
    d = ImageDraw.Draw(im)
    # هالة دافية في نص الشارع
    layer = Image.new("RGB", (W, H), (0, 0, 0))
    gl = ImageDraw.Draw(layer)
    gl.ellipse([300, 240, 900, 620], fill=(120, 60, 34))
    layer = layer.filter(ImageFilter.GaussianBlur(90))
    im = Image.blend(im, Image.blend(im, layer, 0.55), 0.75)
    d = ImageDraw.Draw(im)

    # مباني على الجانبين
    def building(x, w, top, warm):
        d.rectangle([x, top, x + w, 560], fill=(30, 22, 34))
        d.rectangle([x, top, x + w, top + 6], fill=(52, 38, 50))
        yy = top + 26
        while yy < 540:
            xx = x + 18
            while xx < x + w - 24:
                lit = (xx * 7 + yy * 3) % 11 < 5
                c = (232, 176, 96) if lit else (58, 44, 58)
                if lit and warm:
                    c = (240, 190, 110)
                d.rectangle([xx, yy, xx + 13, yy + 20], fill=c)
                xx += 30
            yy += 40

    building(-30, 300, 150, True)
    building(880, 340, 110, True)
    building(230, 130, 300, False)
    building(820, 120, 280, False)

    # شارع مبلول
    d.rectangle([0, 545, W, H], fill=(22, 16, 22))
    for i in range(26):
        x = 20 + i * 47
        d.line([(x, 560), (x - 6, 640)], fill=(90, 52, 40), width=3)
    # انعكاس دافي
    layer = Image.new("RGB", (W, H), (0, 0, 0))
    gl = ImageDraw.Draw(layer)
    gl.ellipse([380, 540, 760, 700], fill=(150, 84, 44))
    layer = layer.filter(ImageFilter.GaussianBlur(40))
    im = Image.blend(im, layer, 0.30)
    d = ImageDraw.Draw(im)

    # الشخصية
    cx, base = 560, 540
    body = (28, 18, 22)
    d.ellipse([cx - 24, base - 250, cx + 24, base - 202], fill=body)            # راس
    d.polygon([(cx - 34, base - 196), (cx + 34, base - 196), (cx + 26, base - 90),
               (cx - 26, base - 90)], fill=body)                                # جسم
    d.line([(cx - 14, base - 96), (cx - 22, base)], fill=body, width=16)        # رجل
    d.line([(cx + 14, base - 96), (cx + 24, base)], fill=body, width=16)
    d.line([(cx - 30, base - 180), (cx - 46, base - 120)], fill=body, width=12)  # دراع
    d.line([(cx + 30, base - 180), (cx + 52, base - 140)], fill=body, width=12)
    # فانوس
    d.ellipse([cx + 44, base - 156, cx + 76, base - 124], fill=(250, 206, 138))
    layer = Image.new("RGB", (W, H), (0, 0, 0))
    gl = ImageDraw.Draw(layer)
    gl.ellipse([cx + 6, base - 200, cx + 116, base - 84], fill=(190, 120, 50))
    layer = layer.filter(ImageFilter.GaussianBlur(34))
    im = Image.blend(im, layer, 0.55)
    d = ImageDraw.Draw(im)
    # خط نور على حرف الشخصية
    d.line([(cx + 22, base - 240), (cx + 34, base - 196)], fill=(244, 196, 130), width=3)
    d.line([(cx + 26, base - 186), (cx + 30, base - 96)], fill=(214, 150, 96), width=3)
    return overlay_text(im, "سُهيل", "SUHAIL")


def zill():
    im = grad((22, 14, 18), (58, 30, 20))
    # شمس كبيرة
    layer = Image.new("RGB", (W, H), (0, 0, 0))
    gl = ImageDraw.Draw(layer)
    gl.ellipse([560, 110, 1000, 550], fill=(196, 140, 70))
    layer = layer.filter(ImageFilter.GaussianBlur(70))
    im = Image.blend(im, layer, 0.65)
    d = ImageDraw.Draw(im)
    d.ellipse([600, 150, 960, 510], fill=(226, 178, 112))

    # كثبان
    d.polygon([(0, 470), (260, 380), (520, 470), (760, 400), (1040, 470), (1200, 430), (1200, 675), (0, 675)],
              fill=(120, 62, 38))
    d.polygon([(0, 520), (320, 460), (700, 530), (1000, 480), (1200, 520), (1200, 675), (0, 675)],
              fill=(78, 40, 28))

    # التنين: جسم + جناحين + رقبة + راس + ديل
    cx, cy = 640, 300
    gold = (232, 176, 108)
    body = [
        # الجناح الشمال
        [(cx - 40, cy + 10), (cx - 210, cy - 110), (cx - 150, cy + 20), (cx - 250, cy - 10),
         (cx - 130, cy + 80), (cx - 60, cy + 50)],
        # الجناح اليمين
        [(cx + 40, cy + 10), (cx + 220, cy - 130), (cx + 160, cy + 10), (cx + 270, cy - 30),
         (cx + 140, cy + 80), (cx + 60, cy + 50)],
    ]
    for w in body:
        d.polygon([(x + 4, y + 4) for x, y in w], fill=gold)
        d.polygon(w, fill=(26, 14, 12))
    # الجسم
    d.ellipse([cx - 70, cy - 30, cx + 70, cy + 60], fill=gold)
    d.ellipse([cx - 66, cy - 26, cx + 66, cy + 56], fill=(26, 14, 12))
    # الرقبة والراس
    d.polygon([(cx + 40, cy - 10), (cx + 130, cy - 150), (cx + 165, cy - 140), (cx + 80, cy + 20)],
              fill=gold)
    d.polygon([(cx + 42, cy - 12), (cx + 126, cy - 144), (cx + 158, cy - 134), (cx + 76, cy + 14)],
              fill=(26, 14, 12))
    d.polygon([(cx + 130, cy - 170), (cx + 230, cy - 176), (cx + 190, cy - 132), (cx + 140, cy - 130)],
              fill=(26, 14, 12))
    d.polygon([(cx + 150, cy - 172), (cx + 168, cy - 214), (cx + 182, cy - 168)], fill=(26, 14, 12))
    # الديل
    d.polygon([(cx - 60, cy + 20), (cx - 200, cy + 90), (cx - 300, cy + 70), (cx - 240, cy + 40),
               (cx - 150, cy + 56), (cx - 66, cy + 44)], fill=(26, 14, 12))
    # عين
    d.ellipse([cx + 176, cy - 162, cx + 190, cy - 148], fill=(240, 190, 110))

    # معسكر صغير يملأ الفراغ
    for i, (x, y, s) in enumerate([(90, 560, 1.0), (170, 600, 0.8), (60, 640, 0.7)]):
        d.rectangle([x, y - 60 * s, x + 4 * s, y], fill=(30, 16, 12))
        d.polygon([(x + 4 * s, y - 60 * s), (x + 56 * s, y - 44 * s), (x + 4 * s, y - 30 * s)], fill=(150, 66, 44))
    return overlay_text(im, "ظِلّ التِّنِّين", "SHADOW OF THE DRAGON")


if __name__ == "__main__":
    for fn, slug in [(suhail, "suhail"), (zill, "zill")]:
        im = fn()
        im.save(f"/downloads/new-{slug}.png", "PNG")
        im.save(os.path.join(B, "covers", slug + ".webp"), "WEBP", quality=86, method=6)
        print(slug, "done")
