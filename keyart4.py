# -*- coding: utf-8 -*-
"""أغلفة الـ١٩ الباقيين — عنصر حقيقي من كل لعبة، نفس قالب سُهيل والتنين."""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import keyart as K
from keyart3 import grad, add_light, text_band, taper, bez

B = os.path.dirname(os.path.abspath(__file__))
W, H = K.W, K.H

def base(top, bottom, glow=None):
    im = grad(top, bottom)
    if glow:
        box, col, blur, gain = glow
        im = add_light(im, box, col, blur, gain)
    return im

def sun(im, cx, cy, r, col=(248, 214, 158), ring=None):
    d = ImageDraw.Draw(im)
    if ring:
        d.ellipse([cx-r*1.12, cy-r*1.12, cx+r*1.12, cy+r*1.12], fill=ring)
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=col)
    return im

def grain(im, n=900, alpha=26, seed=7):
    random.seed(seed)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for _ in range(n):
        x = random.randint(0, W-1); y = random.randint(0, H-1)
        v = random.randint(150, 255)
        d.point((x, y), fill=(v, v, v, alpha))
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")

def glowdot(im, x, y, r, col, blur=18, gain=1.0):
    return add_light(im, [x-r, y-r, x+r, y+r], col, blur, gain)

# ============ المشاهد ============
def birka():
    im = base((30, 44, 46), (72, 96, 84), ([240, 210, 760, 620], (24, 64, 58), 90, 0.9))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 520), (300, 440), (640, 520), (980, 452), (1200, 510), (1200, 675), (0, 675)], fill=(46, 38, 34))
    d.ellipse([420, 330, 780, 610], fill=(18, 30, 32))
    d.ellipse([436, 344, 764, 596], fill=(38, 128, 124))
    d.ellipse([470, 366, 730, 574], fill=(58, 168, 158))
    im = glowdot(im, 600, 470, 210, (30, 110, 104), 70, 0.55)
    d = ImageDraw.Draw(im)
    d.ellipse([492, 384, 708, 556], fill=(74, 190, 176))
    random.seed(3)
    for a in range(0, 360, 18):
        r = 300 + random.randint(-18, 18)
        x = 600 + int(r*math.cos(math.radians(a)))
        y = 470 + int(r*0.62*math.sin(math.radians(a)))
        w = random.randint(26, 44); h = random.randint(34, 74)
        if y < 240: continue
        d.rectangle([x-w//2, y-h, x+w//2, y], fill=(34, 28, 30))
        d.rectangle([x-w//2+6, y-h+8, x-w//2+14, y-h+18], fill=(252, 214, 148))
        d.rectangle([x+w//2-14, y-h+8, x+w//2-6, y-h+18], fill=(252, 214, 148))
    d.ellipse([560, 430, 640, 510], outline=(226, 240, 230), width=3)
    d.line([(600, 400), (600, 470)], fill=(226, 240, 230), width=3)
    d.line([(600, 470), (628, 452)], fill=(226, 240, 230), width=3)
    return grain(text_band(im, None, None, start=470, maxdark=235))

def bla_leil():
    im = base((16, 18, 34), (54, 34, 46))
    im = sun(im, 900, 170, 96, (246, 240, 216), ring=(238, 232, 208))
    im = glowdot(im, 900, 170, 220, (60, 56, 76), 80, 0.5)
    d = ImageDraw.Draw(im)
    def block(x, y, w, h):
        d.rectangle([x, y, x+w, H], fill=(20, 18, 28))
        for i in range(3):
            d.rectangle([x+8+i*12, y+14, x+14+i*12, y+26], fill=(150, 128, 96))
    block(40, 380, 190, 300); block(250, 330, 150, 340); block(430, 420, 130, 260)
    block(700, 350, 170, 330); block(890, 400, 140, 280); block(1050, 340, 160, 340)
    d.rectangle([300, 180, 336, 340], fill=(20, 18, 28))
    d.polygon([(296, 180), (318, 130), (340, 180)], fill=(20, 18, 28))
    d.ellipse([306, 210, 330, 236], fill=(226, 186, 120))
    x0, y0 = 620, 330
    d.ellipse([x0-12, y0-40, x0+12, y0-16], fill=(10, 9, 14))
    d.line([(x0, y0-14), (x0-4, y0+16)], fill=(10, 9, 14), width=11)
    d.line([(x0-4, y0+16), (x0-24, y0+40)], fill=(10, 9, 14), width=8)
    d.line([(x0-4, y0+16), (x0+16, y0+34)], fill=(10, 9, 14), width=8)
    d.line([(x0, y0-24), (x0-22, y0-44)], fill=(10, 9, 14), width=7)
    d.line([(x0, y0-24), (x0+20, y0-48)], fill=(10, 9, 14), width=7)
    for i in range(5):
        d.line([(x0+30+i*26, y0-70-i*10), (x0+50+i*26, y0-70-i*10)], fill=(120, 110, 130), width=2)
    return grain(text_band(im, None, None, start=470, maxdark=235))

def dusk_slice():
    im = base((58, 30, 54), (176, 92, 58), ([300, 180, 900, 640], (120, 60, 40), 90, 0.6))
    im = sun(im, 600, 300, 150, (238, 170, 110))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 560), (360, 500), (760, 566), (1200, 512), (1200, 675), (0, 675)], fill=(52, 26, 28))
    cx, cy = 600, 430
    d.polygon([(cx-230, cy-40), (cx-20, cy-90), (cx-20, cy+130), (cx-230, cy+90)], fill=(240, 228, 202))
    d.polygon([(cx+230, cy-40), (cx+20, cy-90), (cx+20, cy+130), (cx+230, cy+90)], fill=(228, 214, 186))
    d.line([(cx, cy-90), (cx, cy+130)], fill=(150, 122, 92), width=6)
    for i in range(5):
        d.line([(cx-206, cy-24+i*26), (cx-44, cy-60+i*22)], fill=(150, 130, 104), width=3)
        d.line([(cx+44, cy-60+i*22), (cx+206, cy-24+i*26)], fill=(150, 130, 104), width=3)
    im = glowdot(im, 600, 210, 130, (196, 116, 56), 60, 0.9)
    d = ImageDraw.Draw(im)
    d.ellipse([556, 166, 644, 254], outline=(250, 224, 176), width=4)
    d.ellipse([578, 188, 622, 232], fill=(250, 224, 176))
    for a in range(0, 360, 45):
        x = 600 + int(74*math.cos(math.radians(a))); y = 210 + int(74*math.sin(math.radians(a)))
        d.line([(600, 210), (x, y)], fill=(250, 224, 176), width=2)
    return grain(text_band(im, None, None, start=470, maxdark=235))

def fish():
    im = base((28, 56, 74), (120, 152, 130))
    im = sun(im, 860, 190, 88, (250, 222, 160))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 430, W, H], fill=(24, 66, 82))
    d.polygon([(0, 430), (240, 400), (520, 434), (820, 402), (1200, 432), (1200, 430)], fill=(34, 86, 100))
    d.ellipse([820, 380, 1120, 470], fill=(56, 42, 32))
    d.polygon([(860, 400), (900, 330), (940, 400)], fill=(38, 60, 44))
    d.polygon([(950, 398), (1000, 300), (1050, 398)], fill=(30, 50, 38))
    d.polygon([(300, 470), (620, 470), (580, 512), (340, 512)], fill=(28, 20, 20))
    d.line([(460, 470), (460, 300)], fill=(28, 20, 20), width=6)
    d.line([(460, 300), (600, 250)], fill=(28, 20, 20), width=5)
    d.line([(600, 250), (620, 470)], fill=(226, 226, 226), width=2)
    d.ellipse([444, 268, 476, 300], fill=(24, 16, 16))
    d.polygon([(438, 300), (486, 300), (478, 400), (446, 400)], fill=(24, 16, 16))
    for x, y, s in [(560, 560, 1.0), (700, 610, 0.8), (860, 570, 1.1), (1000, 620, 0.9)]:
        d.ellipse([x, y, x+60*s, y+30*s], fill=(240, 178, 96))
        d.polygon([(x, y+15*s), (x-26*s, y-4*s), (x-26*s, y+34*s)], fill=(240, 178, 96))
    return grain(text_band(im, None, None, start=470, maxdark=235))

def ghabash():
    im = base((10, 16, 22), (26, 40, 48))
    im = add_light(im, [520, -120, 760, 420], (70, 120, 130), 90, 0.9)
    d = ImageDraw.Draw(im)
    for i in range(9):
        y = 300 + i*42
        d.arc([300-i*10, y, 900+i*10, y+120+i*16], 200, 340, fill=(120, 190, 200), width=3)
    d.polygon([(600, 120), (640, 120), (720, 675), (520, 675)], fill=(150, 216, 222))
    im = glowdot(im, 620, 140, 150, (110, 190, 200), 60, 0.85)
    d = ImageDraw.Draw(im)
    d.ellipse([586, 106, 654, 174], fill=(240, 250, 250))
    hx, hy = 400, 520
    d.ellipse([hx-40, hy-24, hx+40, hy+40], fill=(8, 12, 16))
    for i in range(4):
        d.line([(hx-30+i*20, hy-16), (hx-40+i*22, hy-84)], fill=(8, 12, 16), width=13)
    return grain(text_band(im, None, None, start=470, maxdark=235))

def hares():
    im = base((52, 34, 40), (128, 82, 54))
    im = sun(im, 300, 190, 84, (240, 196, 132))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 500), (300, 452), (640, 512), (980, 462), (1200, 500), (1200, 675), (0, 675)], fill=(70, 40, 32))
    d.polygon([(690, 120), (740, 120), (764, 520), (666, 520)], fill=(226, 206, 170))
    d.polygon([(740, 120), (740, 520), (764, 520), (740, 120)], fill=(196, 176, 142))
    d.polygon([(690, 120), (715, 96), (740, 120)], fill=(240, 224, 190))
    random.seed(11)
    for i in range(9):
        x = 120 + i*52; y = 470 + random.randint(-14, 14); s = 0.8 + random.random()*0.5
        d.ellipse([x-14*s, y-46*s, x+14*s, y-18*s], fill=(24, 12, 12))
        d.polygon([(x-14*s, y-18*s), (x+14*s, y-18*s), (x+10*s, y), (x-10*s, y)], fill=(24, 12, 12))
        d.line([(x-12*s, y-44*s), (x-22*s, y-64*s)], fill=(24, 12, 12), width=max(2, int(5*s)))
        d.line([(x+12*s, y-44*s), (x+22*s, y-64*s)], fill=(24, 12, 12), width=max(2, int(5*s)))
    im = glowdot(im, 715, 300, 110, (150, 110, 60), 46, 0.6)
    return grain(text_band(im, None, None, start=470, maxdark=235))

def hisn():
    im = base((40, 26, 44), (146, 86, 56))
    im = sun(im, 950, 160, 78, (238, 190, 126))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 470), (280, 420), (600, 486), (940, 430), (1200, 470), (1200, 675), (0, 675)], fill=(96, 52, 34))
    d.rectangle([180, 250, 780, 520], fill=(64, 34, 26))
    for x in range(180, 780, 60):
        d.rectangle([x, 220, x+34, 254], fill=(64, 34, 26))
    d.rectangle([430, 330, 560, 520], fill=(28, 14, 12))
    d.arc([430, 280, 560, 380], 180, 360, fill=(28, 14, 12), width=4)
    d.rectangle([446, 350, 476, 520], fill=(150, 92, 54))
    im = glowdot(im, 495, 430, 120, (150, 90, 44), 50, 0.55)
    d = ImageDraw.Draw(im)
    random.seed(5)
    for i in range(11):
        x = 800 + (i % 6)*62; y = 560 + (i//6)*46 + random.randint(-8, 8)
        d.ellipse([x-12, y-38, x+12, y-14], fill=(22, 10, 10))
        d.polygon([(x-12, y-14), (x+12, y-14), (x+9, y), (x-9, y)], fill=(22, 10, 10))
        d.line([(x, y-30), (x+22, y-52)], fill=(22, 10, 10), width=4)
    return grain(text_band(im, None, None, start=470, maxdark=235))

def hitta():
    im = base((40, 58, 64), (110, 140, 110))
    d = ImageDraw.Draw(im)
    cols = [(88, 148, 96), (196, 176, 108), (86, 148, 172), (166, 108, 82), (120, 168, 110)]
    random.seed(21)
    y = 180; row = 0
    while y < 640:
        x = -60
        while x < W:
            w = random.randint(110, 190); h = random.randint(70, 110)
            c = cols[(row + (x // 140)) % len(cols)]
            d.polygon([(x, y), (x+w, y-14), (x+w-16, y+h), (x-14, y+h+12)], fill=c)
            x += w - 10
        y += 92; row += 1
    random.seed(9)
    for i in range(14):
        x = random.randint(60, W-100); y = random.randint(240, 560)
        d.rectangle([x, y, x+42, y+34], fill=(58, 40, 34))
        d.polygon([(x-4, y), (x+21, y-22), (x+46, y)], fill=(150, 68, 46))
        d.rectangle([x+14, y+12, x+28, y+34], fill=(250, 214, 150))
    d.polygon([(760, 640), (900, 470), (1040, 640)], fill=(72, 150, 190))
    d.polygon([(880, 640), (1000, 520), (1120, 640)], fill=(88, 168, 204))
    return grain(text_band(im, None, None, start=470, maxdark=235))

def ink_range():
    im = base((238, 232, 218), (222, 214, 196))
    d = ImageDraw.Draw(im)
    random.seed(4)
    for i in range(7):
        x0 = random.randint(60, 300); y0 = random.randint(120, 520)
        pts = [(x0, y0)]
        for j in range(5):
            pts.append((x0 + j*90 + random.randint(-30, 30), y0 + random.randint(-40, 40)))
        d.line(pts, fill=(16, 14, 18), width=random.choice([10, 16, 22]), joint="curve")
    for i in range(16):
        x = random.randint(40, W-40); y = random.randint(80, 600); r = random.randint(4, 22)
        d.ellipse([x-r, y-r*0.8, x+r, y+r*0.8], fill=(16, 14, 18))
    cx, cy = 900, 420
    d.ellipse([cx-16, cy-52, cx+16, cy-20], fill=(16, 14, 18))
    d.line([(cx, cy-20), (cx, cy+40)], fill=(16, 14, 18), width=14)
    d.line([(cx, cy+40), (cx-24, cy+86)], fill=(16, 14, 18), width=10)
    d.line([(cx, cy+40), (cx+24, cy+86)], fill=(16, 14, 18), width=10)
    d.line([(cx, cy-8), (cx-34, cy+18)], fill=(16, 14, 18), width=9)
    d.line([(cx, cy-8), (cx+34, cy-34)], fill=(16, 14, 18), width=9)
    return grain(text_band(im, None, None, start=470, maxdark=235))

def khenaqa():
    im = base((18, 10, 30), (44, 16, 52))
    im = glowdot(im, 600, 470, 330, (120, 40, 140), 90, 0.7)
    d = ImageDraw.Draw(im)
    d.ellipse([260, 300, 940, 660], outline=(236, 62, 180), width=8)
    d.ellipse([300, 330, 900, 640], outline=(96, 220, 240), width=4)
    cx, cy = 600, 380
    d.ellipse([cx-22, cy-60, cx+22, cy-16], fill=(12, 10, 16))
    d.line([(cx, cy-16), (cx, cy+70)], fill=(12, 10, 16), width=16)
    d.line([(cx, cy+70), (cx-40, cy+140)], fill=(12, 10, 16), width=12)
    d.line([(cx, cy+70), (cx+40, cy+140)], fill=(12, 10, 16), width=12)
    d.line([(cx, cy+10), (cx-56, cy+44)], fill=(12, 10, 16), width=10)
    d.line([(cx, cy+10), (cx+56, cy-20)], fill=(12, 10, 16), width=10)
    d.line([(cx+56, cy-20), (cx+120, cy-70)], fill=(240, 240, 246), width=7)
    random.seed(13)
    for i in range(6):
        x = random.randint(120, 1080); y = random.randint(60, 300)
        d.line([(x, y), (x+26, y+46)], fill=(230, 230, 236), width=5)
        d.line([(x-8, y+40), (x+34, y+6)], fill=(236, 62, 180), width=4)
    for x in (250, 950):
        d.ellipse([x-16, 330, x+16, 366], fill=(28, 22, 34))
        d.line([(x, 366), (x, 440)], fill=(28, 22, 34), width=12)
        d.line([(x, 440), (x-22, 490)], fill=(28, 22, 34), width=9)
        d.line([(x, 440), (x+22, 490)], fill=(28, 22, 34), width=9)
    return grain(text_band(im, None, None, start=470, maxdark=235))

def mada():
    im = base((64, 40, 72), (196, 128, 132))
    im = sun(im, 880, 200, 96, (250, 226, 190))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 500), (300, 460), (640, 520), (980, 468), (1200, 500), (1200, 675), (0, 675)], fill=(86, 62, 68))
    d.rectangle([180, 300, 216, 560], fill=(196, 58, 52))
    d.rectangle([420, 300, 456, 560], fill=(196, 58, 52))
    d.rectangle([150, 280, 486, 306], fill=(214, 72, 62))
    d.rectangle([164, 330, 472, 350], fill=(214, 72, 62))
    d.rectangle([820, 340, 866, 560], fill=(62, 40, 40))
    for cx, cy, r in [(843, 300, 96), (780, 330, 64), (906, 330, 64)]:
        d.ellipse([cx-r, cy-r*0.8, cx+r, cy+r*0.8], fill=(226, 150, 172))
    for x, y, s in [(600, 200, 1.0), (700, 130, 0.7), (520, 110, 0.6)]:
        im = glowdot(im, x, y, int(60*s), (120, 190, 220), 34, 0.9)
        d = ImageDraw.Draw(im)
        d.polygon([(x, y-26*s), (x+18*s, y), (x, y+26*s), (x-18*s, y)], fill=(226, 246, 255))
    random.seed(31)
    for i in range(40):
        x = random.randint(0, W); y = random.randint(60, 560)
        d.ellipse([x, y, x+9, y+6], fill=(240, 176, 196))
    return grain(text_band(im, None, None, start=470, maxdark=235))

def masarat():
    im = base((46, 38, 34), (168, 138, 96))
    im = glowdot(im, 600, 240, 260, (140, 110, 60), 90, 0.5)
    d = ImageDraw.Draw(im)
    cx, cy = 600, 560
    for dx in (-1, 1):
        d.polygon([(cx-96, cy), (cx+96, cy), (cx+dx*300+96, 130), (cx+dx*300-96, 130)], fill=(150, 124, 88))
        d.polygon([(cx-78, cy), (cx+78, cy), (cx+dx*300+78, 136), (cx+dx*300-78, 136)], fill=(206, 182, 140))
    d.polygon([(cx-78, cy), (cx+78, cy), (cx+78, 110), (cx-78, 110)], fill=(214, 192, 150))
    for dx in (-1, 1):
        for k in range(6):
            yy = cy - 40 - k*70
            d.line([(cx+dx*10, yy), (cx+dx*10+dx*0, yy-26)], fill=(240, 228, 196), width=3)
    for x, y, w in [(300, 300, 150), (760, 300, 150), (540, 220, 130)]:
        d.rectangle([x, y, x+w, y+58], fill=(58, 40, 32))
        d.rectangle([x+10, y+16, x+w-10, y+24], fill=(226, 206, 168))
        d.rectangle([x+10, y+34, x+w-30, y+42], fill=(200, 178, 140))
        d.rectangle([x+w//2-4, y+58, x+w//2+4, y+120], fill=(58, 40, 32))
    d.ellipse([cx-16, 470, cx+16, 502], fill=(30, 20, 18))
    d.polygon([(cx-22, 502), (cx+22, 502), (cx+16, 570), (cx-16, 570)], fill=(30, 20, 18))
    return grain(text_band(im, None, None, start=470, maxdark=235))

def myth():
    im = base((18, 20, 34), (86, 54, 50))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 520), (320, 470), (700, 530), (1020, 478), (1200, 516), (1200, 675), (0, 675)], fill=(52, 30, 28))
    for x in (120, 300, 480, 660, 840, 1020):
        d.rectangle([x, 180, x+64, 540], fill=(64, 44, 40))
        d.rectangle([x-8, 168, x+72, 188], fill=(78, 54, 48))
        for i in range(5):
            d.line([(x+10, 220+i*60), (x+54, 220+i*60)], fill=(50, 34, 32), width=4)
    for i, x in enumerate((184, 364, 544, 724, 904)):
        lit = i < 3
        d.rectangle([x-8, 400, x+8, 500], fill=(40, 26, 24))
        if lit:
            im = glowdot(im, x, 386, 54, (200, 120, 40), 26, 1.0)
            d = ImageDraw.Draw(im)
            d.polygon([(x, 350), (x+16, 400), (x-16, 400)], fill=(252, 208, 140))
        else:
            d.polygon([(x, 362), (x+12, 400), (x-12, 400)], fill=(70, 50, 46))
    # الظل: كائن واقف بقرنين وإيدين مفرودين
    sx, sy = 1040, 470
    d.polygon([(sx-64, sy), (sx+64, sy), (sx+44, sy-150), (sx-44, sy-150)], fill=(10, 8, 14))
    d.ellipse([sx-34, sy-232, sx+34, sy-158], fill=(10, 8, 14))
    d.polygon(taper(bez((sx-22, sy-224), (sx-46, sy-286), (sx-74, sy-300)), 9, 2), fill=(10, 8, 14))
    d.polygon(taper(bez((sx+22, sy-224), (sx+46, sy-286), (sx+74, sy-300)), 9, 2), fill=(10, 8, 14))
    d.polygon(taper(bez((sx-48, sy-140), (sx-104, sy-190), (sx-150, sy-176)), 12, 3), fill=(10, 8, 14))
    d.polygon(taper(bez((sx+48, sy-140), (sx+104, sy-190), (sx+150, sy-176)), 12, 3), fill=(10, 8, 14))
    d.ellipse([sx-16, sy-206, sx-6, sy-196], fill=(240, 120, 60))
    d.ellipse([sx+6, sy-206, sx+16, sy-196], fill=(240, 120, 60))
    return grain(text_band(im, None, None, start=470, maxdark=235))

def neon_rain():
    im = base((14, 12, 26), (40, 22, 48))
    d = ImageDraw.Draw(im)
    random.seed(8)
    for x in range(-40, W, 120):
        h = random.randint(260, 460)
        d.rectangle([x, H-h, x+104, H], fill=(18, 16, 28))
        for y in range(H-h+20, H-60, 44):
            for xx in range(x+12, x+96, 30):
                if random.random() < 0.5:
                    d.rectangle([xx, y, xx+16, y+22], fill=(240, 200, 130))
    signs = [("NEON", 120, 300, (236, 62, 180)), ("24", 420, 240, (86, 224, 240)), ("OPEN", 760, 320, (250, 190, 70))]
    for txt, x, y, col in signs:
        im = glowdot(im, x+60, y+30, 120, tuple(int(c*0.5) for c in col), 44, 1.0)
        d = ImageDraw.Draw(im)
        d.rectangle([x, y, x+150, y+64], outline=col, width=4)
        fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
        d.text((x+18, y+14), txt, font=fs, fill=col)
    d.rectangle([0, 560, W, H], fill=(22, 18, 32))
    for x, col in [(180, (236, 62, 180)), (480, (86, 224, 240)), (820, (250, 190, 70))]:
        for i in range(9):
            d.line([(x-30+i*8, 566), (x-70+i*14, 675)], fill=col, width=3)
    random.seed(17)
    for i in range(120):
        x = random.randint(0, W); y = random.randint(0, H-40)
        d.line([(x, y), (x-6, y+26)], fill=(150, 170, 200), width=2)
    cx, cy = 560, 500
    d.arc([cx-90, cy-120, cx+90, cy-10], 180, 360, fill=(16, 14, 22), width=10)
    d.polygon([(cx-90, cy-65), (cx+90, cy-65), (cx+90, cy-50), (cx-90, cy-50)], fill=(16, 14, 22))
    d.line([(cx, cy-50), (cx, cy+90)], fill=(16, 14, 22), width=10)
    d.ellipse([cx-18, cy-40, cx+18, cy-4], fill=(16, 14, 22))
    d.polygon([(cx-26, cy), (cx+26, cy), (cx+18, cy+120), (cx-18, cy+120)], fill=(16, 14, 22))
    return grain(text_band(im, None, None, start=470, maxdark=235))

def nizal():
    im = base((30, 18, 22), (120, 54, 44))
    im = sun(im, 600, 300, 200, (176, 96, 62))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 540), (360, 500), (760, 556), (1200, 508), (1200, 675), (0, 675)], fill=(38, 20, 20))
    for cx, flip in ((380, 1), (820, -1)):
        d.ellipse([cx-20, 330, cx+20, 372], fill=(14, 10, 12))
        d.polygon([(cx-24, 372), (cx+24, 372), (cx+16, 500), (cx-16, 500)], fill=(14, 10, 12))
        d.line([(cx-16, 500), (cx-30, 570)], fill=(14, 10, 12), width=12)
        d.line([(cx+16, 500), (cx+30, 570)], fill=(14, 10, 12), width=12)
        d.line([(cx+flip*18, 400), (cx+flip*80, 350)], fill=(14, 10, 12), width=12)
        d.line([(cx+flip*80, 350), (cx+flip*150, 250)], fill=(238, 238, 242), width=6)
    random.seed(23)
    for i in range(18):
        x = random.randint(520, 680); y = random.randint(220, 420)
        d.line([(x, y), (x+random.randint(-16, 16), y+random.randint(-16, 16))], fill=(252, 214, 150), width=2)
    return grain(text_band(im, None, None, start=470, maxdark=235))

def sakura():
    im = base((40, 34, 62), (200, 140, 150))
    im = sun(im, 880, 180, 88, (252, 230, 200))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 500), (340, 460), (700, 520), (1000, 470), (1200, 500), (1200, 675), (0, 675)], fill=(64, 52, 60))
    d.rectangle([600, 300, 820, 500], fill=(46, 38, 48))
    for lvl, (x0, x1, y) in enumerate([(620, 800, 300), (650, 770, 240), (680, 740, 190)]):
        d.polygon([(x0, y), ((x0+x1)//2, y-46), (x1, y)], fill=(58, 46, 56))
        d.rectangle([x0, y, x1, y+40], fill=(46, 38, 48))
    d.rectangle([120, 330, 160, 540], fill=(196, 58, 52))
    d.rectangle([330, 330, 370, 540], fill=(196, 58, 52))
    d.rectangle([90, 306, 400, 336], fill=(214, 72, 62))
    d.rectangle([460, 380, 500, 540], fill=(56, 38, 36))
    for cx, cy, r in [(480, 330, 88), (420, 360, 58), (540, 360, 58)]:
        d.ellipse([cx-r, cy-r*0.8, cx+r, cy+r*0.8], fill=(230, 156, 178))
    random.seed(41)
    for i in range(46):
        x = random.randint(0, W); y = random.randint(40, 600)
        d.ellipse([x, y, x+9, y+6], fill=(244, 186, 204))
    return grain(text_band(im, None, None, start=470, maxdark=235))

def souq():
    im = base((240, 226, 200), (226, 206, 176))
    d = ImageDraw.Draw(im)
    baskets = [(180, (196, 74, 62)), (600, (86, 152, 96)), (1020, (214, 160, 60))]
    for x, col in baskets:
        d.polygon([(x-130, 430), (x+130, 430), (x+100, 560), (x-100, 560)], fill=(150, 110, 70))
        d.rectangle([x-130, 418, x+130, 438], fill=(120, 88, 56))
        d.ellipse([x-120, 440, x+120, 500], fill=col)
    random.seed(19)
    for i in range(9):
        x = 180 + random.randint(-90, 90); y = 420 + random.randint(-16, 12)
        d.ellipse([x-22, y-22, x+22, y+22], fill=(226, 88, 64))
        d.line([(x, y-24), (x+6, y-40)], fill=(86, 140, 70), width=4)
    for i in range(8):
        x = 600 + random.randint(-90, 90); y = 420 + random.randint(-14, 12)
        d.ellipse([x-26, y-16, x+26, y+16], fill=(96, 168, 96))
    for i in range(8):
        x = 1020 + random.randint(-90, 90); y = 420 + random.randint(-14, 12)
        d.polygon([(x, y-26), (x+18, y+18), (x-18, y+18)], fill=(238, 176, 62))
    d.rectangle([0, 588, W, H], fill=(176, 140, 96))
    d.rectangle([0, 580, W, 596], fill=(140, 106, 70))
    # رف علوي بسلال صغيرة
    d.rectangle([0, 214, W, 226], fill=(150, 112, 74))
    for x, col in [(120, (226, 88, 64)), (330, (96, 168, 96)), (560, (238, 176, 62)), (800, (226, 88, 64)), (1030, (96, 168, 96))]:
        d.polygon([(x-54, 214), (x+54, 214), (x+40, 156), (x-40, 156)], fill=(160, 118, 76))
        d.ellipse([x-46, 162, x+46, 200], fill=col)
    d.line([(600, 300), (600, 380)], fill=(70, 52, 40), width=6)
    d.polygon([(600, 396), (584, 368), (616, 368)], fill=(70, 52, 40))
    return grain(text_band(im, None, None, start=470, maxdark=235))

def tarab():
    im = base((34, 22, 40), (110, 60, 52))
    im = glowdot(im, 600, 360, 300, (150, 90, 40), 90, 0.7)
    d = ImageDraw.Draw(im)
    d.polygon([(300, 520), (330, 520), (400, 300), (380, 296)], fill=(196, 140, 78))
    d.ellipse([366, 270, 410, 320], fill=(120, 76, 44))
    d.line([(300, 520), (400, 300)], fill=(226, 176, 108), width=2)
    d.line([(470, 520), (560, 320)], fill=(214, 186, 128), width=12)
    for i in range(5):
        d.ellipse([474+i*16, 500-i*38, 480+i*16, 506-i*38], fill=(60, 40, 30))
    d.ellipse([660, 380, 860, 560], fill=(150, 84, 52))
    d.ellipse([676, 396, 844, 544], fill=(226, 206, 172))
    d.ellipse([700, 420, 820, 520], fill=(150, 84, 52))
    for r in (120, 170, 220, 270):
        d.arc([600-r, 340-r*0.7, 600+r, 340+r*0.7], 200, 340, fill=(250, 214, 150), width=3)
    return grain(text_band(im, None, None, start=470, maxdark=235))

def thonis():
    im = base((10, 34, 52), (20, 74, 96))
    im = add_light(im, [420, -80, 780, 520], (60, 130, 150), 90, 0.85)
    d = ImageDraw.Draw(im)
    for x in (500, 600, 700):
        d.polygon([(x, 0), (x+40, 0), (x+180, 675), (x-60, 675)], fill=(34, 104, 126))
    for x in (160, 340, 820, 1000):
        d.rectangle([x, 260, x+80, 600], fill=(16, 58, 74))
        d.rectangle([x-10, 246, x+90, 268], fill=(22, 70, 88))
        for i in range(4):
            d.line([(x+14, 300+i*70), (x+66, 300+i*70)], fill=(12, 44, 58), width=6)
    d.polygon([(440, 600), (600, 300), (760, 600)], fill=(16, 58, 74))
    random.seed(29)
    for i in range(14):
        x = random.randint(60, W-80); y = random.randint(120, 600); s = random.choice([0.6, 0.8, 1.0])
        d.ellipse([x, y, x+46*s, y+22*s], fill=(96, 190, 190))
        d.polygon([(x, y+11*s), (x-18*s, y-2*s), (x-18*s, y+24*s)], fill=(96, 190, 190))
    for i in range(20):
        x = random.randint(0, W); y = random.randint(60, 640); r = random.randint(3, 8)
        d.ellipse([x, y, x+r, y+r], outline=(140, 210, 214), width=2)
    d.polygon([(380, 250), (700, 250), (660, 290), (420, 290)], fill=(28, 22, 24))
    return grain(text_band(im, None, None, start=470, maxdark=235))

SCENES = [
    (birka, "birka"), (bla_leil, "bla-leil"), (dusk_slice, "dusk-slice"),
    (fish, "fish"), (ghabash, "ghabash"), (hares, "hares-almasalla"),
    (hisn, "hisn-al-raml"), (hitta, "hitta"), (ink_range, "ink-range"),
    (khenaqa, "khenaqa"), (mada, "mada"), (masarat, "masarat"),
    (myth, "myth"), (neon_rain, "neon-rain"), (nizal, "nizal"),
    (sakura, "sakura-sky"), (souq, "souq"), (tarab, "tarab"), (thonis, "thonis"),
]

if __name__ == "__main__":
    os.makedirs("/downloads/covers", exist_ok=True)
    for fn, slug in SCENES:
        im = fn()
        im.save(f"/downloads/covers/{slug}.png", "PNG")
        im.save(os.path.join(B, "covers", slug + ".webp"), "WEBP", quality=86, method=6)
        im.save(os.path.join(B, "og", slug + ".jpg"), "JPEG", quality=84)
        print(slug, "ok")

def meen_yaaref():
    im = base((26, 18, 24), (74, 40, 30))
    im = glowdot(im, 600, 330, 300, (150, 70, 30), 100, 0.85)
    d = ImageDraw.Draw(im)
    # حلقات تركيز
    for r, a in [(300, 40), (230, 60), (170, 80)]:
        d.ellipse([600-r, 330-r*0.82, 600+r, 330+r*0.82], outline=(120, 70, 46), width=2)
    # علامة استفهام متوهّجة
    f = K.F("Tajawal-Black.ttf", 430)
    for dx, dy in [(0, 0)]:
        d.text((600+dx, 330+dy), "؟", font=f, fill=(196, 74, 34), anchor="mm", direction="rtl", language="ar")
    im = glowdot(im, 600, 330, 200, (170, 80, 40), 70, 0.8)
    d = ImageDraw.Draw(im)
    d.text((600, 330), "؟", font=f, fill=(250, 214, 150), anchor="mm", direction="rtl", language="ar")
    # نقط وأرقام حوالين
    random.seed(37)
    for i in range(26):
        x = random.randint(60, W-60); y = random.randint(60, 600)
        if 380 < x < 820 and 120 < y < 560: continue
        r = random.choice([3, 4, 6])
        d.ellipse([x, y, x+r, y+r], fill=(226, 176, 118))
    # شريط أرضي
    d.polygon([(0, 560), (300, 528), (640, 570), (980, 534), (1200, 566), (1200, 675), (0, 675)], fill=(28, 16, 16))
    return grain(text_band(im, None, None, start=470, maxdark=235))

    im = meen_yaaref()
    im.save("/downloads/covers/meen-yaaref.png", "PNG")
    im.save(os.path.join(B, "covers", "meen-yaaref.webp"), "WEBP", quality=86, method=6)
    im.save(os.path.join(B, "og", "meen-yaaref.jpg"), "JPEG", quality=84)
    print("meen-yaaref ok")

def blad_alsirab():
    # ليل صحراوي: سماء غامقة ونجوم، مدينة سيلويت على الأفق، قافلة قريبة
    im = base((14, 16, 34), (58, 40, 52))
    random.seed(77)
    d = ImageDraw.Draw(im)
    for i in range(140):
        x = random.randint(0, W); y = random.randint(0, 420)
        r = random.choice([1, 1, 1, 2])
        d.point((x, y), fill=(226, 226, 240))
    im = add_light(im, [300, 330, 1000, 520], (120, 70, 46), 90, 0.9)
    d = ImageDraw.Draw(im)
    im = glowdot(im, 880, 180, 90, (90, 84, 110), 46, 0.8)
    d = ImageDraw.Draw(im)
    d.ellipse([830, 130, 930, 230], fill=(246, 240, 222))
    hz = 468
    random.seed(5)
    x = 120
    while x < 1080:
        w = random.randint(26, 58)
        h = random.randint(24, 96)
        d.rectangle([x, hz-h, x+w, hz], fill=(18, 14, 22))
        if random.random() < 0.35:
            d.polygon([(x-6, hz-h), (x+w//2, hz-h-random.randint(20, 44)), (x+w+6, hz-h)], fill=(18, 14, 22))
        if random.random() < 0.25:
            d.ellipse([x-8, hz-h-30, x+w+8, hz-h+6], fill=(18, 14, 22))
        for k in range(random.randint(1, 3)):
            wx = x + random.randint(6, max(8, w-10)); wy = hz - random.randint(12, max(14, h-14))
            d.rectangle([wx, wy, wx+5, wy+8], fill=(240, 196, 120))
        x += w + random.randint(8, 26)
    d.polygon([(0, hz), (300, hz-26), (640, hz+10), (980, hz-30), (1200, hz-4), (1200, 675), (0, 675)], fill=(52, 36, 40))
    d.polygon([(0, 540), (340, 500), (700, 556), (1010, 512), (1200, 548), (1200, 675), (0, 675)], fill=(34, 24, 30))
    d.polygon([(0, 620), (420, 584), (900, 636), (1200, 600), (1200, 675), (0, 675)], fill=(22, 16, 20))
    for x, y, s in [(300, 640, 1.6), (430, 656, 1.45), (546, 646, 1.3)]:
        d.ellipse([x-26*s, y-26*s, x+26*s, y+4*s], fill=(14, 10, 14))
        d.ellipse([x+16*s, y-44*s, x+44*s, y-14*s], fill=(14, 10, 14))
        d.polygon([(x+40*s, y-44*s), (x+52*s, y-56*s), (x+50*s, y-40*s)], fill=(14, 10, 14))
        for i in range(4):
            d.line([(x-16*s+i*11*s, y), (x-16*s+i*11*s, y+30*s)], fill=(14, 10, 14), width=max(2, int(5*s)))
    mirage = Image.new("RGB", (W, H), (0, 0, 0))
    md = ImageDraw.Draw(mirage)
    md.rectangle([0, hz-16, W, hz+34], fill=(120, 92, 84))
    mirage = mirage.filter(ImageFilter.GaussianBlur(26))
    im = Image.blend(im, mirage, 0.22)
    return grain(text_band(im, None, None, start=470, maxdark=235))
