# -*- coding: utf-8 -*-
import json, os, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter

B = os.path.dirname(os.path.abspath(__file__))
W, H = 720, 405
SAND = (227, 200, 154)
WHITE = (255, 255, 255)

def ar(t):
    return t

def F(path, size):
    return ImageFont.truetype(os.path.join(B, "fonts", path), size)

def crop169(im):
    w, h = im.size
    target = 16/9
    if w/h > target:
        nw = int(h*target); box = ((w-nw)//2, 0, (w-nw)//2+nw, h)
    else:
        nh = int(w/target); box = (0, 0, w, nh)
    return im.crop(box).resize((W, H), Image.LANCZOS)

def cover_from_shot(src, title, sub, out):
    im = Image.open(src).convert("RGB")
    im = crop169(im)
    im = im.filter(ImageFilter.GaussianBlur(0.4))
    # scrim
    scrim = Image.new("L", (1, H))
    for y in range(H):
        t = max(0.0, (y - int(H*0.42)) / (H*0.58))
        scrim.putpixel((0, y), int(255 * (t**1.6)))
    scrim = scrim.resize((W, H))
    dark = Image.new("RGB", (W, H), (4, 5, 7))
    im = Image.composite(dark, im, scrim.point(lambda v: int(v*0.9)))
    d = ImageDraw.Draw(im)
    # title
    ft = F("Tajawal-Black.ttf", 44)
    tw = d.textlength(title, font=ft, direction="rtl", language="ar")
    tx, ty = 34, H - 96
    d.rectangle([14, ty+6, 17, ty+40], fill=SAND)
    d.text((tx, ty), title, font=ft, fill=WHITE, direction="rtl", language="ar")
    # subtitle (latin, tracked)
    fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 11)
    x = tx
    for ch in sub.upper():
        d.text((x, ty+58), ch, font=fs, fill=(226, 214, 196))
        x += d.textlength(ch, font=fs) + 2.2
    # ©
    fc = F("Tajawal-Regular.ttf", 11)
    c = "© جمال أيمن ٢٠٢٦"
    cw = d.textlength(c, font=fc, direction="rtl", language="ar")
    d.text((W - cw - 16, H - 26), c, font=fc, fill=(210, 200, 185), direction="rtl", language="ar")
    im.save(out, "WEBP", quality=80, method=6)
    return im

def cover_from_design(src, out):
    im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    im.save(out, "WEBP", quality=80, method=6)
    return im

games = []
for p in sorted(glob.glob(os.path.join(B, "data/games/*.json"))):
    games.append(json.load(open(p, encoding="utf-8")))

os.makedirs(os.path.join(B, "covers"), exist_ok=True)
os.makedirs(os.path.join(B, "shots"), exist_ok=True)
os.makedirs(os.path.join(B, "og"), exist_ok=True)
report = []
for g in games:
    slug = g["slug"]
    shot = os.path.join(B, "shots", slug + ".png")
    design = os.path.join(B, "gcovers", slug + ".jpg")
    out = os.path.join(B, "covers", slug + ".webp")
    if os.path.exists(shot):
        im = cover_from_shot(shot, g["ar"]["name"], g["en"]["name"], out)
        # gallery shot: plain, no text overlay
        raw = crop169(Image.open(shot).convert("RGB"))
        raw.save(os.path.join(B, "shots", slug + "-1.webp"), "WEBP", quality=76, method=6)
    elif os.path.exists(design):
        im = cover_from_design(design, out)
        im.save(os.path.join(B, "shots", slug + "-1.webp"), "WEBP", quality=76, method=6)
    else:
        report.append("MISSING cover: " + slug); continue
    im.resize((1200, 675), Image.LANCZOS).save(os.path.join(B, "og", slug + ".jpg"), "JPEG", quality=80, optimize=True)
print("\n".join(report) if report else "all covers ok")
for f in sorted(glob.glob(os.path.join(B, "covers/*.webp"))):
    print(os.path.basename(f), os.path.getsize(f)//1024, "KB")
