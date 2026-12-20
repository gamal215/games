# -*- coding: utf-8 -*-
import os, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import keyart as K
B = os.path.dirname(os.path.abspath(__file__)); W, H = K.W, K.H

def grad(top, bottom):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bottom[i]-top[i])*t) for i in range(3)))
    return im

def add_glow(im, box, color, blur, strength):
    layer = Image.new("RGB", (W, H), (0,0,0))
    ImageDraw.Draw(layer).ellipse(box, fill=color)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    return Image.blend(im, layer, strength)

def text_band(im, name, sub, start=430, maxdark=246, panel=False):
    if name is None:
        top = Image.new("L",(1,H),0)
        for y in range(H):
            t = max(0.0, 1 - y/150.0)
            top.putpixel((0,y), int(120*(t**1.5)))
        top = top.resize((W,H))
        im = Image.composite(Image.new("RGB",(W,H),(8,6,8)), im, top)
        band = Image.new("L",(1,H),0)
        for y in range(H):
            t = max(0.0, (y-start)/(H-start))
            band.putpixel((0,y), int(maxdark*(t**1.9)))
        band = band.resize((W,H))
        return Image.composite(Image.new("RGB",(W,H),(6,6,8)), im, band)
    # سكام فوق عشان اللوجو يتقرا
    top = Image.new("L",(1,H),0)
    for y in range(H):
        t = max(0.0, 1 - y/150.0)
        top.putpixel((0,y), int(150*(t**1.5)))
    top = top.resize((W,H))
    im = Image.composite(Image.new("RGB",(W,H),(8,6,8)), im, top)
    if panel:
        pl = Image.new("RGBA",(W,H),(0,0,0,0))
        ImageDraw.Draw(pl).rectangle([36,424,436,604], fill=(8,6,10,178))
        pl = pl.filter(ImageFilter.GaussianBlur(26))
        im = Image.alpha_composite(im.convert("RGBA"), pl).convert("RGB")
    band = Image.new("L",(1,H),0)
    for y in range(H):
        t = max(0.0, (y-start)/(H-start))
        band.putpixel((0,y), int(maxdark*(t**1.9)))
    band = band.resize((W,H))
    im = Image.composite(Image.new("RGB",(W,H),(6,6,8)), im, band)
    d = ImageDraw.Draw(im)
    WHITE=(252,248,240); SHADOW=(6,5,7)
    def stext(xy, txt, font, fill, direction="rtl", shadow=2):
        d.text((xy[0]+shadow, xy[1]+shadow), txt, font=font, fill=SHADOW, direction=direction, language="ar")
        d.text(xy, txt, font=font, fill=fill, direction=direction, language="ar")
    d.rectangle([54,470,60,546], fill=K.SAND)
    fn = K.F("Tajawal-Black.ttf", 66)
    stext((78,452), name, fn, WHITE, shadow=3)
    fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",17)
    x=80
    for ch in sub.upper():
        d.text((x+1,557), ch, font=fs, fill=SHADOW)
        d.text((x,556), ch, font=fs, fill=(246,232,208)); x += d.textlength(ch,font=fs)+3.4
    stext((54,46), "دُكان", K.F("Tajawal-Bold.ttf",19), WHITE, shadow=2)
    fc = K.F("Tajawal-Regular.ttf",17); right=W-54; phrase="© جمال أيمن"
    pw = d.textlength(phrase, font=fc, direction="rtl", language="ar")
    stext((right-pw, H-52), phrase, fc, WHITE, shadow=2)
    yw = d.textlength("٢٠٢٦", font=fc, direction="ltr", language="ar")
    d.text((right-pw-yw-9+2, H-52+2), "٢٠٢٦", font=fc, fill=SHADOW, direction="ltr", language="ar")
    d.text((right-pw-yw-9, H-52), "٢٠٢٦", font=fc, fill=WHITE, direction="ltr", language="ar")
    return im

def add_light(im, box, color, blur, gain=1.0):
    layer = Image.new("RGB",(W,H),(0,0,0))
    ImageDraw.Draw(layer).ellipse(box, fill=color)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    if gain != 1.0:
        layer = layer.point(lambda v: min(255, int(v*gain)))
    return ImageChops.add(im, layer)

def suhail():
    from PIL import ImageChops
    im = grad((44,28,52),(150,84,52))
    im = add_light(im, [260,240,980,660], (96,52,26), 100, 1.0)
    d = ImageDraw.Draw(im)
    def building(x,w,top,tone,warm):
        d.rectangle([x,top,x+w,600], fill=tone)
        d.rectangle([x,top,x+w,top+8], fill=K.shade(tone,1.5))
        yy=top+22
        while yy<572:
            xx=x+14
            while xx<x+w-24:
                lit=(xx*7+yy*3)%13<4
                d.rectangle([xx,yy,xx+13,yy+19], fill=(warm if lit else K.shade(tone,0.7)))
                xx+=42
            yy+=52
    building(-40,340,80,(40,26,40),(255,200,120))
    building(870,390,58,(40,26,40),(255,200,120))
    building(232,116,236,(30,20,34),(244,180,108))
    building(836,104,222,(30,20,34),(244,180,108))
    # فوانيس معلقة
    for i,x in enumerate(range(150,1150,180)):
        y = 118 + (i%3)*16
        d.line([(x,0),(x,y-10)], fill=(58,36,34), width=2)
        d.ellipse([x-6,y-9,x+6,y+11], fill=(255,208,140))
        im = add_light(im, [x-34,y-34,x+34,y+38], (96,54,22), 22, 1.0)
    d = ImageDraw.Draw(im)
    # أرضية
    d.rectangle([0,600,W,H], fill=(34,22,28))
    for i in range(30):
        x=6+i*42
        d.line([(x,610),(x-10,675)], fill=(120,70,46), width=3)
    # الشخصية
    cx, base = 566, 604
    B2 = (18,10,14)
    d.polygon([(cx-52,base),(cx+56,base),(cx+40,base-210),(cx-38,base-210)], fill=B2)   # عباية
    d.polygon([(cx-38,base-210),(cx+40,base-210),(cx+30,base-244),(cx-30,base-244)], fill=B2)  # كتف
    d.ellipse([cx-32,base-318,cx+32,base-250], fill=B2)                                  # راس
    d.polygon([(cx-34,base-300),(cx+34,base-300),(cx+30,base-262),(cx-30,base-262)], fill=B2)  # طرح
    d.line([(cx+34,base-236),(cx+96,base-286)], fill=B2, width=17)   # دراع رافعة
    d.line([(cx-34,base-236),(cx-66,base-168)], fill=B2, width=16)
    # الفانوس
    lx, ly = cx+120, base-306
    d.line([(cx+96,base-286),(lx+6,ly+6)], fill=(60,40,36), width=3)
    d.polygon([(lx-20,ly-6),(lx+20,ly-6),(lx+15,ly+52),(lx-15,ly+52)], fill=(52,30,26))
    d.polygon([(lx-15,ly),(lx+15,ly),(lx+11,ly+46),(lx-11,ly+46)], fill=(255,214,146))
    im = add_light(im, [lx-140,ly-120,lx+150,ly+160], (120,64,26), 62, 0.72)
    im = add_light(im, [lx-56,ly-46,lx+70,ly+84], (110,64,24), 24, 0.7)
    d = ImageDraw.Draw(im)
    d.polygon([(lx-15,ly),(lx+15,ly),(lx+11,ly+46),(lx-11,ly+46)], fill=(255,226,160))
    d.polygon([(lx-8,ly+4),(lx+8,ly+4),(lx+6,ly+40),(lx-6,ly+40)], fill=(255,244,206))
    # حرف مضيّء
    d.line([(cx+26,base-310),(cx+30,base-262)], fill=(252,214,158), width=3)
    d.line([(cx+44,base-244),(cx+36,base-120)], fill=(230,166,104), width=3)
    d.line([(cx+92,base-282),(cx+46,base-240)], fill=(230,166,104), width=2)
    # انعكاس على الأرض
    im = add_light(im, [lx-90,600,lx+120,700], (120,64,26), 40, 0.9)
    return text_band(im, None, None, start=470, maxdark=235)

def bez(p0,p1,p2,n=16):
    out=[]
    for i in range(n+1):
        t=i/n; u=1-t
        out.append((u*u*p0[0]+2*u*t*p1[0]+t*t*p2[0], u*u*p0[1]+2*u*t*p1[1]+t*t*p2[1]))
    return out

def taper(pts,w0,w1):
    left=[]; right=[]; n=len(pts)
    for i,(x,y) in enumerate(pts):
        x0,y0 = pts[max(0,i-1)]; x1,y1 = pts[min(n-1,i+1)]
        dx,dy = x1-x0, y1-y0; L = math.hypot(dx,dy) or 1
        nx,ny = -dy/L, dx/L; w = w0+(w1-w0)*i/(n-1)
        left.append((x+nx*w,y+ny*w)); right.append((x-nx*w,y-ny*w))
    return left+right[::-1]

def dragon_layer():
    lay = Image.new("RGBA",(900,720),(0,0,0,0)); d = ImageDraw.Draw(lay)
    DARK=(26,12,10,255); MID=(44,22,18,255)
    S=(632,268)                      # أعلى الكتف
    T1=(474,64); T2=(620,34)
    V1=(548,112); V2=(716,238)
    # الجناح البعيد (ورا، أغمق شوية)
    d.polygon([(604,258),(452,116),(534,150),(556,80),(586,252)], fill=(46,22,18,255))
    # الجناح القريب: من الكتف ولبرّه
    d.polygon([S,T1,V1,T2,V2], fill=DARK)
    for tip in (T1,T2):
        d.polygon(taper(bez(S,((S[0]+tip[0])/2+6,(S[1]+tip[1])/2),tip,12),20,3), fill=MID)
    # الجسم
    d.ellipse([524,268,706,378], fill=DARK)
    # الرقبة
    d.polygon(taper(bez((668,296),(742,224),(778,168)),42,24), fill=DARK)
    # الراس: طويل وضيق من قدام
    d.polygon([(756,148),(812,152),(876,168),(872,182),(806,186),(760,180)], fill=DARK)
    d.polygon([(812,152),(872,168),(866,176),(810,172)], fill=MID)      # الفك السفلي
    d.polygon([(756,146),(800,140),(806,156),(758,160)], fill=DARK)     # الجمجمة
    d.polygon(taper(bez((768,148),(742,120),(714,112)),9,3), fill=DARK) # قرن
    d.polygon(taper(bez((786,144),(772,122),(756,112)),7,3), fill=DARK)
    # الديل + طرف سهم
    d.polygon(taper(bez((540,348),(420,394),(300,342)),36,6), fill=DARK)
    d.polygon([(306,342),(252,326),(272,344),(252,360)], fill=DARK)
    # رجلين مطويّة تحت (طاير)
    d.polygon(taper([(596,372),(586,440),(578,462)],19,6), fill=DARK)
    d.polygon(taper([(672,372),(692,438),(700,458)],18,6), fill=DARK)
    # عين
    d.ellipse([818,160,834,172], fill=(252,214,150,255))
    return lay

def zill():
    im = grad((86,34,28),(214,126,62))
    d = ImageDraw.Draw(im)
    d.ellipse([352,48,1048,744], fill=(248,206,140))
    d.ellipse([372,68,1028,724], fill=(252,218,158))
    lay = dragon_layer()
    im = Image.alpha_composite(im.convert("RGBA"), lay.crop((190,0,1090,720)).resize((W,H))).convert("RGB")
    d = ImageDraw.Draw(im)
    # كثبان داكنة قدام
    d.polygon([(0,486),(280,398),(540,486),(800,414),(1060,486),(1200,446),(1200,675),(0,675)], fill=(120,60,34))
    d.polygon([(0,540),(330,478),(700,552),(1010,496),(1200,536),(1200,675),(0,675)], fill=(74,36,24))
    d.polygon([(0,608),(420,562),(900,614),(1200,580),(1200,675),(0,675)], fill=(44,20,16))
    for x,y,s2 in [(74,596,1.0),(150,634,0.8),(44,666,0.7)]:
        d.rectangle([x,y-56*s2,x+4*s2,y], fill=(28,15,11))
        d.polygon([(x+4*s2,y-56*s2),(x+52*s2,y-40*s2),(x+4*s2,y-26*s2)], fill=(52,24,18))
    return text_band(im, None, None, start=470, maxdark=235)

if __name__ == "__main__":
    for fn, slug in [(suhail,"suhail"),(zill,"zill")]:
        im = fn(); im.save(f"/downloads/new-{slug}.png","PNG")
        im.save(os.path.join(B,"covers",slug+".webp"),"WEBP",quality=86,method=6)
        print(slug,"done")
