# -*- coding: utf-8 -*-
"""يبني صفحات المتجر من data/ — صفحة لكل لعبة، عربي وإنجليزي، مع SEO."""
import json, os, glob, html
from urllib.parse import quote

B = os.path.dirname(os.path.abspath(__file__))
SITE = json.load(open(os.path.join(B, "data/site.json"), encoding="utf-8"))
GAMES = sorted([json.load(open(p, encoding="utf-8")) for p in glob.glob(os.path.join(B, "data/games/*.json"))], key=lambda g: g["order"])
PROJ = sorted([json.load(open(p, encoding="utf-8")) for p in glob.glob(os.path.join(B, "data/projects/*.json"))], key=lambda g: g["order"])
URL = SITE["url"].rstrip("/") + "/"
import hashlib
_css = open(os.path.join(B, "assets/style.css"), "rb").read()
_js = open(os.path.join(B, "assets/app.js"), "rb").read()
V = hashlib.md5(_css + _js).hexdigest()[:6]
# اسم الملف بيتغيّر مع كل تعديل عشان كاش GitHub Pages ميسيبش نسخة قديمة
open(os.path.join(B, f"assets/style-{V}.css"), "wb").write(_css)
open(os.path.join(B, f"assets/app-{V}.js"), "wb").write(_js)
import shutil as _sh
_cov = sorted(os.listdir(os.path.join(B, "covers")))
CV = hashlib.md5("".join(f"{f}:{os.path.getsize(os.path.join(B,'covers',f))}" for f in _cov).encode()).hexdigest()[:6]
for _d in ("covers", "og"):
    _t = os.path.join(B, f"{_d}-{CV}")
    os.makedirs(_t, exist_ok=True)
    for f in os.listdir(os.path.join(B, _d)):
        _sh.copyfile(os.path.join(B, _d, f), os.path.join(_t, f))

AR_D = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
def ad(s):
    return str(s).translate(AR_D)
def esc(s):
    return html.escape(str(s), quote=True)

CAT_AR = {"action": "أكشن", "adventure": "مغامرة", "calm": "هادي", "strategy": "استراتيجية", "arcade": "سريعة", "learn": "تعليمي", "story": "حكاية"}
CAT_EN = {"action": "Action", "adventure": "Adventure", "calm": "Calm", "strategy": "Strategy", "arcade": "Quick", "learn": "Learning", "story": "Story"}

STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.6l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.5 6.1 20.6l1.2-6.5L2.5 9.5l6.6-.9z"/></svg>'
def stars(r):
    full = int(round(r))
    on = ('<i class="on">' + STAR + '</i>') * full
    off = ('<i>' + STAR + '</i>') * (5 - full)
    return '<span class="stars">' + on + off + '</span>'

LAT = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
def playtime_txt(g, lang):
    v = g["playtime"]
    if lang == "ar":
        return v
    if v == "مفتوح":
        return "Open-ended"
    v = v.translate(LAT).replace("دقايق", "min").replace("دقيقة", "min").strip()
    return v

def size_txt(g, lang):
    mb = g.get("size_mb") or 0
    if mb >= 1:
        v = (f"{mb:.1f}".rstrip("0").rstrip(".")) if mb < 10 else f"{mb:.0f}"
        return (f"≈ {ad(v)} ميجا" if lang == "ar" else f"≈ {v} MB")
    kb = max(30, int(mb * 1000))
    return (f"≈ {ad(kb)} كيلو" if lang == "ar" else f"≈ {kb} KB")

def head(lang, title, desc, base, canon, og_img=None, extra=""):
    brand = SITE['name_ar'] if lang == 'ar' else SITE['name_en']
    t = esc(title) if brand in title else f"{esc(title)} | {brand}"
    og = f"{URL}{og_img.lstrip('/')}" if og_img else ""
    alt = canon.replace("/en/", "/") if lang == "en" else canon.replace("/g/", "/en/g/")
    ogtags = ""
    if og:
        ogtags = (f'<meta property="og:image" content="{esc(og)}">'
                  f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="675">'
                  f'<meta name="twitter:card" content="summary_large_image">')
    return f"""<!doctype html>
<html lang="{lang}" dir="{'rtl' if lang == 'ar' else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canon)}">
<link rel="alternate" hreflang="ar" href="{esc(alt if lang == 'en' else canon)}">
<link rel="alternate" hreflang="en" href="{esc(canon if lang == 'en' else alt)}">
<meta name="theme-color" content="#0b0c0f">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE['name_ar']}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canon)}">
{ogtags}
<link rel="icon" href="{base}assets/icon.svg" type="image/svg+xml">
<link rel="preload" href="{base}assets/fonts/Tajawal-Bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}assets/style-{V}.css">
{extra}
</head>
<body>
"""

def header(lang, base):
    home = base + "index.html"
    terms = base + "terms.html"
    sub = base + "submit.html"
    about_ = base + "about.html"
    if lang == "ar":
        nav = (f'<a class="hide-s" href="{terms}">الشروط</a>'
               f'<a class="hide-s" href="{sub}">قدّم لعبتك</a>'
               f'<a class="hide-s" href="{about_}">المطوّر</a>')
        other_t = "English"
        en_href = base + "en/index.html"
        name, tag = SITE["name_ar"], "DOKKAN"
    else:
        nav = (f'<a class="hide-s" href="{terms}">Terms</a>'
               f'<a class="hide-s" href="{sub}">Submit a game</a>'
               f'<a class="hide-s" href="{about_}">Developer</a>')
        other_t = "العربية"
        en_href = base + "index.html"
        name, tag = SITE["name_en"], "دُكّان"
    return f"""<header><div class="wrap bar">
<a class="logo" href="{home}">{name}<span>{tag}</span></a>
<nav>{nav}<a class="lang" href="{en_href}">{other_t}</a></nav>
</div></header>
"""

def footer(lang, base):
    if lang == "ar":
        txt = f"© جمال أيمن {ad(2026)} · كل الألعاب مجانية"
        links = (f'<a href="{base}terms.html">الشروط</a><a href="{base}submit.html">قدّم لعبتك</a>'
                 f'<a href="{base}about.html">المطوّر</a><a href="{base}en/index.html">English</a>')
    else:
        txt = "© Gamal Ayman 2026 · All games are free"
        links = (f'<a href="{base}terms.html">Terms</a><a href="{base}submit.html">Submit a game</a>'
                 f'<a href="{base}about.html">Developer</a><a href="{base}index.html">العربية</a>')
    return f'<footer><div class="wrap row">{links}<span class="cc">{txt}</span></div></footer>\n</body></html>\n'

def game_card(g, lang, base, lazy=True):
    d = g["ar"] if lang == "ar" else g["en"]
    cat = (CAT_AR if lang == "ar" else CAT_EN)[g["cat"]]
    rt = ad(f'{g["rating"]:.1f}'.replace(".", "٫")) if lang == "ar" else f'{g["rating"]:.1f}'
    tags = " ".join(d["tags"])
    lz = 'loading="lazy"' if lazy else ''
    return (f'<a class="card" href="{base}g/{g["slug"]}.html" data-name="{esc(d["name"])} {esc(d["sub"])}" '
            f'data-tags="{esc(tags)} {esc(d["short"])}" data-cat="{g["cat"]}" data-rating="{g["rating"]}" data-date="{g["released"]}">'
            f'<div class="ph"><img src="{base}covers-{CV}/{g["slug"]}.webp" alt="{esc(d["name"])}" width="720" height="405" '
            f'{lz}></div>'
            f'<div class="b"><h3>{esc(d["name"])}</h3><div class="sub">{esc(d["sub"])}</div>'
            f'<div class="meta">{stars(g["rating"])}<span>{esc(cat)}</span></div>'
            f'</div></a>')

def proj_card(p, lang):
    d = p["ar"] if lang == "ar" else p["en"]
    return (f'<a class="pcard" style="--ac:{p["accent"]}" href="{esc(p["url"])}" target="_blank" rel="noopener">'
            f'<div class="tag">{esc(d["tag"])}</div><h3>{esc(d["name"])}</h3><p>{esc(d["short"])}</p></a>')

def home(lang):
    base = "" if lang == "ar" else "../"
    f = GAMES[0]
    fd = f["ar"] if lang == "ar" else f["en"]
    if lang == "ar":
        title = "دُكّان — ألعاب ومشاريع جمال أيمن"
        desc = f"متجر ألعاب عربي: {ad(len(GAMES))} لعبة تلعبها في المتصفح من غير تحميل، ومشاريع جمال أيمن كلها في مكان واحد."
        h1 = "ألعاب تلعبها من غير تحميل"
        kick, cta = "لعبة الأسبوع", "العب دلوقتي"
        band_b, band_s, band_a = SITE["freedom_ar"], "المتجر مش بيراقب الأفكار، بيراقب الضرر بس.", "اقرا الشروط"
        sec1, sec1s = "الألعاب", ad(len(GAMES)) + " لعبة"
        ph = "دوّر على لعبة…"
        chips = [("all", "الكل")] + list(CAT_AR.items())
        sort_opts = [("new", "الأحدث"), ("rating", "الأعلى تقييمًا"), ("name", "الاسم")]
        sec2, sec2s = "مشاريع", "غير الألعاب"
        empty = "مفيش لعبة بالاسم ده."
    else:
        title = "DOKKAN — games and projects by Gamal Ayman"
        desc = f"An Arabic game store: {len(GAMES)} games playable in the browser with nothing to install, and all of Gamal Ayman's projects in one place."
        h1 = "Games you play without installing"
        kick, cta = "Game of the week", "Play now"
        band_b, band_s, band_a = SITE["freedom_en"], "The store does not police ideas. It polices harm.", "Read the terms"
        sec1, sec1s = "Games", f"{len(GAMES)} games"
        ph = "Search a game…"
        chips = [("all", "All")] + list(CAT_EN.items())
        sort_opts = [("new", "Newest"), ("rating", "Top rated"), ("name", "Name")]
        sec2, sec2s = "Projects", "Beyond games"
        empty = "No game with that name."
    chip_html = "".join(f'<button class="chip" data-cat="{k}" aria-pressed="{"true" if k == "all" else "false"}">{v}</button>' for k, v in chips)
    sort_html = "".join(f'<option value="{v}">{t}</option>' for v, t in sort_opts)
    cards = "\n".join(game_card(g, lang, base, lazy=(i > 3)) for i, g in enumerate(GAMES))
    projs = "\n".join(proj_card(p, lang) for p in PROJ)
    schema = json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": SITE["name_ar"], "url": URL,
                         "inLanguage": ["ar", "en"], "publisher": {"@type": "Person", "name": "جمال أيمن"}}, ensure_ascii=False)
    return head(lang, title, desc, base, URL if lang == "ar" else URL + "en/", f"og-{CV}/{f['slug']}.jpg",
                f'<script type="application/ld+json">{schema}</script>') + header(lang, base) + f"""
<main class="wrap">
<a class="hero" href="{base}g/{f['slug']}.html">
<img src="{base}covers-{CV}/{f['slug']}.webp" alt="{esc(fd['name'])}" width="720" height="405" fetchpriority="high">
<div class="ov"><div class="kick">{kick}</div><h1>{esc(fd['name'])}</h1><p>{esc(fd['short'])}</p>
<span class="cta">{cta} ←</span></div></a>

<div class="band"><b>{esc(band_b)}</b><small>{esc(band_s)}</small><a href="{base}terms.html">{band_a}</a></div>

<section class="sec" id="games">
<div class="sec-h"><h2>{sec1}</h2><span>{sec1s}</span></div>
<div class="tools">
  <div class="search"><input id="q" type="search" placeholder="{ph}" autocomplete="off" aria-label="{sec1}"></div>
  <select id="sort" aria-label="sort">{sort_html}</select>
</div>
<div class="chips" id="chips">{chip_html}</div>
<div class="grid" id="grid">
{cards}
<div class="empty" id="empty" hidden>{empty}</div>
</div>
</section>

<section class="sec">
<div class="sec-h"><h2>{sec2}</h2><span>{sec2s}</span></div>
<div class="pgrid">{projs}</div>
</section>
</main>
<script src="{base}assets/app-{V}.js" defer></script>
""" + footer(lang, base)

def game_page(g, lang):
    base = "../" if lang == "ar" else "../../"
    d = g["ar"] if lang == "ar" else g["en"]
    cat = (CAT_AR if lang == "ar" else CAT_EN)[g["cat"]]
    canon = (URL + f'g/{g["slug"]}.html') if lang == "ar" else (URL + f'en/g/{g["slug"]}.html')
    size = size_txt(g, lang)
    rt = ad(f'{g["rating"]:.1f}'.replace(".", "٫")) if lang == "ar" else f'{g["rating"]:.1f}'
    if lang == "ar":
        meta = [("التصنيف", cat), ("تقييمنا", stars(g["rating"])), ("وقت اللعب", g["playtime"]), ("الحجم", size)]
        play, dl, back, shots_t, more = "العب دلوقتي", "حمّل APK", "→ كل الألعاب", "من جوّه اللعبة", "شوف كمان"
        note = "اللعبة بتفتح في المتصفح — مفيش تحميل ولا حساب."
        apk_note = f'<div class="note">نسخة APK للتثبيت — {ad(g.get("apk_mb", ""))} ميجا، وتشتغل أوفلاين.</div>'
        apk_small = f'{ad(g.get("apk_mb", ""))} ميجا'
    else:
        meta = [("Category", cat), ("Our rating", stars(g["rating"])), ("Play time", playtime_txt(g, "en")), ("Size", size)]
        play, dl, back, shots_t, more = "Play now", "Download APK", "→ All games", "From inside the game", "More games"
        note = "The game opens in the browser — no download, no account."
        apk_note = f'<div class="note">An APK to install — {g.get("apk_mb", "")} MB, works offline.</div>'
        apk_small = f'{g.get("apk_mb", "")} MB'
    meta_html = ""
    for k, v in meta:
        if k in ("تقييمنا", "Our rating"):
            meta_html += f'<span>{esc(k)}: {stars(g["rating"])}</span>'
        else:
            meta_html += f'<span>{esc(k)}: {esc(v)}</span>'
    shot_file = os.path.join(B, "shots", g["slug"] + "-1.webp")
    shots_html = (f'<img src="{base}shots/{g["slug"]}-1.webp" alt="{esc(d["name"])}" loading="lazy" width="720" height="405">'
                  if os.path.exists(shot_file) else "")
    tags = "".join(f'<span>{esc(t)}</span>' for t in d["tags"])
    apk = ""
    if g.get("apk"):
        apk = f'<a class="btn s" href="{esc(g["apk"])}" rel="noopener">{dl} <small>{apk_small}</small></a>'
    rel = [x for x in GAMES if x["cat"] == g["cat"] and x["slug"] != g["slug"]][:4]
    if len(rel) < 3:
        rel += [x for x in GAMES if x["slug"] != g["slug"] and x not in rel][:3 - len(rel)]
    rel_html = "\n".join(game_card(x, lang, base) for x in rel)
    schema = json.dumps({"@context": "https://schema.org", "@type": "VideoGame", "name": d["name"],
                         "alternateName": (g["en"]["name"] if lang == "ar" else g["ar"]["name"]),
                         "description": d["long"], "url": canon, "image": f"{URL}og-{CV}/{g['slug']}.jpg",
                         "genre": cat, "applicationCategory": "Game", "operatingSystem": "Any (browser)",
                         "inLanguage": ["ar", "en"], "author": {"@type": "Person", "name": "جمال أيمن"},
                         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EGP",
                                    "availability": "https://schema.org/InStock"}}, ensure_ascii=False)
    return head(lang, f'{d["name"]} — {d["sub"]}', d["short"], base, canon, f'og-{CV}/{g["slug"]}.jpg',
                f'<script type="application/ld+json">{schema}</script>') + header(lang, base) + f"""
<main class="wrap">
<a class="back" href="{base}index.html">{back}</a>
<div class="cover"><img src="{base}covers-{CV}/{g['slug']}.webp" alt="{esc(d['name'])}" width="720" height="405"></div>
<div class="dhead"><h1>{esc(d['name'])}</h1><div class="sub">{esc(d['sub'])}</div></div>
<div class="meta">{meta_html}</div>
<p class="lead">{esc(d['long'])}</p>
<div class="actions"><a class="btn p" href="{esc(g['url'])}" rel="noopener">{play} ←</a>{apk}</div>
<div class="note">{note}</div>
{f'<div class="note">{apk_note}</div>' if g.get('apk') else ''}
<div class="tags">{tags}</div>
{f'<section class="sec"><div class="sec-h"><h2>{shots_t}</h2></div><div class="shots">{shots_html}</div></section>' if shots_html else ''}
<section class="sec"><div class="sec-h"><h2>{more}</h2></div><div class="grid">{rel_html}</div></section>
</main>
""" + footer(lang, base)

TERMS_AR = [
    ("مين إحنا", ["دُكّان متجر ألعاب ومشاريع، بيعرض شغل جمال أيمن وأي مطوّر يقدّم لعبة بعد المراجعة. المتجر مجاني بالكامل، ومفيش أي حاجة بتتحصّل عليها فلوس."]),
    ("الحرية", ["<b>أي لعبة، أي فكرة، أي أسلوب.</b> المتجر مش بيراقب الأفكار، بيراقب الضرر بس. أي أيديولوجية، أي رأي، أي أسلوب رسم، أي موضوع — مسموح طالما مش بيأذي حد."]),
    ("اللي ممنوع", ["الممنوع هو الضرر فقط، ومفيش غيره:",
                    "فيروسات أو برمجيات خبيثة أو أي حاجة بتضر جهاز اللاعب.",
                    "أصول مسروقة: صور أو مزيكا أو خطوط أو كود مش من حقّك تنشره.",
                    "تحرّش أو إساءة أو تشهير بشخص حقيقي.",
                    "نشر بيانات ناس من غير إذنهم.",
                    "أي محتوى جنسي فيه أطفال."]),
    ("المطوّر مسؤول", ["المطوّر مسؤول قانونيًا عن محتوى لعبته وعن الأصول اللي فيها وعن رخصها، وبيضمن إنه عنده حق نشرها. المتجر بيعرضها زي ما وصلته."]),
    ("سحب لعبة", ["المتجر بيشيل أي لعبة فورًا لو اتطلب منه قانونيًا، أو لو ظهر إنها بتأذي حد. مش بناقش الأفكار، بننفّذ القانون."]),
    ("الحقوق", ["كل لعبة حقوقها لأصحابها. «© جمال أيمن» على كل اللي عمله جمال أيمن. ممنوع تنسخ لعبة من المتجر وتنشرها على إنها بتاعتك."]),
    ("الخصوصية", ["مفيش حسابات ولا تتبّع ولا كوكيز إعلانات. البحث والتصنيف بيشتغلوا جوّه المتصفح بتاعك، ومفيش أي بيانات بتتجمّع عنك."]),
    ("التغيير", ["الشروط دي ممكن تتحدّث، والتاريخ اللي فوق بيتغيّر معاها. اللي بيتقدّم للمتجر بيمشي على النسخة المنشورة وقت التقديم."]),
]
TERMS_EN = [
    ("Who we are", ["DOKKAN is a store for games and projects, showing the work of Gamal Ayman and, after review, games from other developers. The store is free; nothing here is paid."]),
    ("Freedom", ["<b>Any game, any idea, any style.</b> The store does not police ideas; it polices harm. Any ideology, opinion, art style or subject is allowed as long as it harms nobody."]),
    ("What is not allowed", ["Harm only, nothing else:",
                             "Viruses, malware or anything that damages a player's device.",
                             "Stolen assets: images, music, fonts or code you have no right to publish.",
                             "Harassment, abuse or defamation of a real person.",
                             "Publishing other people's private data.",
                             "Any sexual content involving children."]),
    ("The developer is responsible", ["The developer is legally responsible for their game, its assets and its licences, and confirms they have the right to publish it. The store shows it as delivered."]),
    ("Taking a game down", ["The store removes any game immediately when legally required to, or when it turns out to be harming someone. We do not argue with ideas; we follow the law."]),
    ("Rights", ["Every game belongs to its maker. Everything Gamal Ayman made carries © Gamal Ayman. Copying a game from the store and publishing it as your own is not allowed."]),
    ("Privacy", ["No accounts, no tracking, no ad cookies. Search and sorting run in your own browser. No data is collected about you."]),
    ("Changes", ["These terms may be updated, and the date above changes with them. A submission follows the version published at the time it was sent."]),
]

def terms(lang):
    base = "" if lang == "ar" else "../"
    blocks = TERMS_AR if lang == "ar" else TERMS_EN
    body = ""
    for h, ps in blocks:
        body += f"<h2>{h}</h2><p>{ps[0]}</p>"
        if len(ps) > 1:
            body += "<ul>" + "".join(f"<li>{p}</li>" for p in ps[1:]) + "</ul>"
    title = "شروط المتجر" if lang == "ar" else "Store terms"
    desc = "شروط دُكّان: حرية كاملة في الأفكار، ومنع الضرر بس." if lang == "ar" else "DOKKAN terms: full freedom of ideas; harm only is not allowed."
    canon = URL + ("terms.html" if lang == "ar" else "en/terms.html")
    date = "آخر تحديث: ٢٠ ديسمبر ٢٠٢٦" if lang == "ar" else "Last updated: 20 December 2026"
    box = SITE["freedom_ar"] if lang == "ar" else SITE["freedom_en"]
    boxs = "المتجر مش بيراقب الأفكار، بيراقب الضرر بس." if lang == "ar" else "The store does not police ideas. It polices harm."
    return head(lang, title, desc, base, canon) + header(lang, base) + f"""
<main class="wrap prose"><h1>{title}</h1><p class="date">{date}</p>
<div class="box"><b>{esc(box)}</b><br><span>{esc(boxs)}</span></div>
{body}
</main>""" + footer(lang, base)

def submit(lang):
    base = "" if lang == "ar" else "../"
    title = "قدّم لعبتك" if lang == "ar" else "Submit a game"
    desc = "ابعت لعبتك لدُكّان: الشروط، واللي محتاجينه، وإزاي تبعت." if lang == "ar" else "Send your game to DOKKAN: the rules, what we need, and how to submit."
    canon = URL + ("submit.html" if lang == "ar" else "en/submit.html")
    body_txt = ("اسم اللعبة:\nالوصف في سطر:\nلينك اللعب:\nهل فيها نسخة تحميل؟\nالتصنيف:\nالاسم اللي تحب يتكتب:\n\n"
                "أنا مسؤول عن محتوى اللعبة وأصولها ورخصها، ومفيش فيها ضرر.")
    iss = ("https://github.com/gamal215/games/issues/new?labels=game&title=" + quote("لعبة جديدة: ")
           + "&body=" + quote(body_txt))
    if lang == "ar":
        body = f"""
<main class="wrap prose"><h1>قدّم لعبتك</h1>
<p class="date">الاستقبال فتح مبدئيًا — أول ما نوصل لمرحلة الاستقبال الكامل هنفتح فورم على المتجر.</p>
<p>دُكّان مش بيراقب الأفكار. لو لعبتك فيها رأي أو أيديولوجية أو أسلوب غريب، ده مش سبب للرفض. الرفض للضرر بس.</p>
<h2>الشروط</h2>
<ul>
<li>اللعبة تلعب في المتصفح (HTML/JS/WebGL)، أو عندها نسخة تتحمّل.</li>
<li>مفيش فيها فيروس أو أي حاجة بتضر جهاز اللاعب.</li>
<li>كل الأصول فيها من حقّك: صور، مزيكا، خطوط، كود.</li>
<li>مفيش فيها تحرّش أو إساءة لشخص حقيقي، ولا نشر بيانات ناس، ولا محتوى جنسي فيه أطفال.</li>
<li>إنت مسؤول قانونيًا عن محتواها، والمتجر بيشيلها لو اتطلب منه قانونيًا.</li>
</ul>
<h2>اللي محتاجينه</h2>
<ul>
<li>اسم اللعبة وسطر واحد بيوصّفها.</li>
<li>لينك اللعب، ولينك التحميل لو فيه.</li>
<li>غلاف أو صورة من جوّه اللعبة — إحنا نظبّط المقاس.</li>
<li>التصنيف ووقت اللعب التقريبي.</li>
</ul>
<h2>الاستقبال</h2>
<div class="box"><b>قريبًا: استقبال ألعاب المبرمجين.</b><br>
<span>الفورم هيفتح هنا، وكل لعبة بتعدّي على فحص قبل النشر. لحد ساعتها المتجر فيه ألعاب جمال أيمن بس.</span></div>
<p class="note">مفيش رسوم، ومفيش حاجة بتتباع في المتجر.</p>
</main>"""
    else:
        body = f"""
<main class="wrap prose"><h1>Submit a game</h1>
<p class="date">Early intake — a full form opens when the store reaches its submission stage.</p>
<p>DOKKAN does not police ideas. An opinion, an ideology or an unusual style is not a reason to refuse a game. Harm is.</p>
<h2>The rules</h2>
<ul>
<li>The game plays in the browser (HTML/JS/WebGL), or has a downloadable build.</li>
<li>No virus or anything that damages a player's device.</li>
<li>Every asset is yours to publish: images, music, fonts, code.</li>
<li>No harassment or abuse of a real person, no publishing people's private data, no sexual content involving children.</li>
<li>You are legally responsible for it, and the store removes it if legally required.</li>
</ul>
<h2>What we need</h2>
<ul><li>The name and one line describing it.</li><li>A play link, and a download link if there is one.</li>
<li>A cover or one screenshot — we handle the size.</li><li>A category and a rough play time.</li></ul>
<h2>Intake</h2>
<div class="box"><b>Coming soon: developer submissions.</b><br>
<span>The form opens here, and every game passes a check before it is published. Until then the store holds Gamal Ayman's games only.</span></div>
<p class="note">No fees, and nothing is sold in the store.</p>
</main>"""
    return head(lang, title, desc, base, canon) + header(lang, base) + body + footer(lang, base)

def about(lang):
    base = "" if lang == "ar" else "../"
    title = "المطوّر" if lang == "ar" else "Developer"
    desc = "جمال أيمن: مدرّس ومطوّر مصري، بيعمل ألعاب وأدوات عربية خفيفة." if lang == "ar" else "Gamal Ayman: an Egyptian teacher and developer making light Arabic games and tools."
    canon = URL + ("about.html" if lang == "ar" else "en/about.html")
    links = ("<ul>"
             '<li><a href="https://github.com/gamal215" target="_blank" rel="noopener">GitHub — gamal215</a></li>'
             '<li><a href="https://gamal-ayman.itch.io/" target="_blank" rel="noopener">itch.io — gamal-ayman</a></li>'
             '<li><a href="https://www.wattpad.com/user/GamalAymanArabic" target="_blank" rel="noopener">Wattpad — GamalAymanArabic</a></li>'
             f'<li><a href="https://gamal215.github.io/projects/" target="_blank" rel="noopener">{"فهرس المشاريع" if lang == "ar" else "Project index"}</a></li>'
             "</ul>")
    if lang == "ar":
        body = f"""
<main class="wrap prose"><h1>جمال أيمن</h1>
<p class="date">مدرّس ومطوّر — مصر</p>
<p>بيعمل ألعاب متصفح وأدوات عربية خفيفة بتشتغل على أي تليفون، من غير تحميل ولا حساب. أغلبها بيبدأ من فكرة صغيرة: حِتّة أرض تتلوّن، شارع نيون، مسلّة محتاجة حارس، أو مزيكا بقت لعبة قتال.</p>
<p>كل حاجة في المتجر مجانية. مفيش إعلانات، ومفيش حسابات، ومفيش تتبّع.</p>
<h2>مكان تاني تلاقيه فيه</h2>
{links}
<h2>عن المتجر</h2>
<p>دُكّان بدأ كرف لألعابه، وبقى بوابة لكل مشاريعه، وهيفتح لكل مطوّر يقدّم لعبة بعد المراجعة. الشروط في <a href="terms.html">صفحة الشروط</a>.</p>
</main>"""
    else:
        body = f"""
<main class="wrap prose"><h1>Gamal Ayman</h1>
<p class="date">Teacher and developer — Egypt</p>
<p>He makes browser games and light Arabic tools that run on any phone, with no download and no account. Most start from one small idea: a plot of land that paints itself, a neon street, an obelisk that needs a guardian, or a melody that became a fighting game.</p>
<p>Everything in the store is free. No ads, no accounts, no tracking.</p>
<h2>Elsewhere</h2>
{links}
<h2>About the store</h2>
<p>DOKKAN began as a shelf for his games, became a door to all his projects, and will open to other developers after review. The rules are on the <a href="terms.html">terms page</a>.</p>
</main>"""
    return head(lang, title, desc, base, canon) + header(lang, base) + body + footer(lang, base)

def write(path, s):
    p = os.path.join(B, path)
    d = os.path.dirname(p)
    if d:
        os.makedirs(d, exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)

write("index.html", home("ar"))
write("en/index.html", home("en"))
for g in GAMES:
    write(f'g/{g["slug"]}.html', game_page(g, "ar"))
    write(f'en/g/{g["slug"]}.html', game_page(g, "en"))
write("terms.html", terms("ar"))
write("en/terms.html", terms("en"))
write("submit.html", submit("ar"))
write("en/submit.html", submit("en"))
write("about.html", about("ar"))
write("en/about.html", about("en"))

urls = ["", "terms.html", "submit.html", "about.html", "en/", "en/terms.html", "en/submit.html", "en/about.html"]
urls += [f'g/{g["slug"]}.html' for g in GAMES] + [f'en/g/{g["slug"]}.html' for g in GAMES]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in urls:
    sm.append(f"<url><loc>{URL}{u}</loc><changefreq>weekly</changefreq></url>")
sm.append("</urlset>")
write("sitemap.xml", "\n".join(sm))
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {URL}sitemap.xml\n")
write("assets/icon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#0b0c0f"/><path d="M18 20h28v7H18zm5 12h18v7H23z" fill="#e0bd85"/><circle cx="32" cy="49" r="4.5" fill="#c9663c"/></svg>')
print("pages:", len(urls) + 2)
