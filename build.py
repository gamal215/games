# -*- coding: utf-8 -*-
"""يبني صفحات المتجر من data/ — صفحة لكل لعبة، عربي وإنجليزي، مع SEO."""
import json, os, glob, html, re, subprocess, collections, urllib.request
from urllib.parse import quote
from i18n_pages import P6

B = os.path.dirname(os.path.abspath(__file__))
SITE = json.load(open(os.path.join(B, "data/site.json"), encoding="utf-8"))
GAMES = sorted([json.load(open(p, encoding="utf-8")) for p in glob.glob(os.path.join(B, "data/games/*.json"))], key=lambda g: g["order"])
PROJ = sorted([json.load(open(p, encoding="utf-8")) for p in glob.glob(os.path.join(B, "data/projects/*.json"))], key=lambda g: g["order"])
URL = SITE["url"].rstrip("/") + "/"
DEV_API = "https://dokkan-dev.becky-assistant.workers.dev"

def _fetch(path):
    """بيقرا من الـWorker وقت البناء. لو الشبكة وقعت، البيلد بيكمّل من غيره."""
    try:
        req = urllib.request.Request(DEV_API + path, headers={"User-Agent": "dokkan-build/1.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:
        return {}

PUBLISHED = (_fetch("/published") or {}).get("games", [])
FEATURED = (_fetch("/featured") or {}).get("featured", [])
import hashlib
_css = open(os.path.join(B, "assets/style.css"), "rb").read()
_js = open(os.path.join(B, "assets/app.js"), "rb").read()
V = hashlib.md5(_css + _js).hexdigest()[:6]
# اسم الملف بيتغيّر مع كل تعديل عشان كاش GitHub Pages ميسيبش نسخة قديمة
open(os.path.join(B, f"assets/style-{V}.css"), "wb").write(_css)
open(os.path.join(B, f"assets/app-{V}.js"), "wb").write(_js)
import shutil as _sh
_cov = sorted(os.listdir(os.path.join(B, "covers")))
try:
    _pc = sorted(os.listdir(os.path.join(B, "pcovers")))
    PV = hashlib.md5("".join(f"{f}:{os.path.getsize(os.path.join(B,'pcovers',f))}" for f in _pc).encode()).hexdigest()[:6]
except Exception:
    PV = "1"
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


LANGS = ["ar", "en", "zh", "ru", "ja"]
DIR = {"ar": "rtl", "en": "ltr", "zh": "ltr", "ru": "ltr", "ja": "ltr"}
LANGNAME = {"ar": "العربية", "en": "English", "zh": "中文", "ru": "Русский", "ja": "日本語"}
I18N = {
 "ar": {"nav": ("الشروط", "قدّم لعبتك", "المطوّر"), "foot": "© جمال أيمن ٢٠٢٦ · كل الألعاب مجانية",
        "h1": "ألعاب تلعبها من غير تحميل", "kick": "لعبة الأسبوع", "cta": "العب دلوقتي",
        "band": "المتجر مش بيراقب الأفكار، بيراقب الضرر بس.", "banda": "اقرا الشروط",
        "sec1": "الألعاب", "games": "لعبة", "ph": "دوّر على لعبة…",
        "cats": ["الكل", "أكشن", "مغامرة", "هادي", "استراتيجية", "سريعة", "تعليمي", "حكاية"],
        "sort": ["الأحدث", "الاسم"], "sec2": "مشاريع", "sec2s": "غير الألعاب",
        "empty": "مفيش لعبة بالاسم ده.", "tag": "DOKKAN"},
 "en": {"nav": ("Terms", "Submit a game", "Developer"), "foot": "© Gamal Ayman 2026 · All games are free",
        "h1": "Games you play without installing", "kick": "Game of the week", "cta": "Play now",
        "band": "The store does not police ideas. It polices harm.", "banda": "Read the terms",
        "sec1": "Games", "games": "games", "ph": "Search a game…",
        "cats": ["All", "Action", "Adventure", "Calm", "Strategy", "Quick", "Learning", "Story"],
        "sort": ["Newest", "Name"], "sec2": "Projects", "sec2s": "Beyond games",
        "empty": "No game with that name.", "tag": "دُكّان"},
 "zh": {"nav": ("条款", "提交游戏", "开发者"), "foot": "© 贾迈勒·艾曼 2026 · 所有游戏免费",
        "h1": "打开就能玩的游戏", "kick": "本周游戏", "cta": "立即开玩",
        "band": "任何游戏，任何想法，任何风格。这里只管伤害，不管想法。", "banda": "阅读条款",
        "sec1": "游戏", "games": "个游戏", "ph": "搜索游戏…",
        "cats": ["全部", "动作", "冒险", "放松", "策略", "快速", "学习", "故事"],
        "sort": ["最新", "名称"], "sec2": "项目", "sec2s": "不只是游戏",
        "empty": "没有找到这个游戏。", "tag": "DOKKAN"},
 "ru": {"nav": ("Условия", "Добавить игру", "Разработчик"), "foot": "© Гамаль Айман 2026 · Все игры бесплатны",
        "h1": "Игры, в которые играешь без установки", "kick": "Игра недели", "cta": "Играть",
        "band": "Любая игра, любая идея, любой стиль. Магазин следит за вредом, а не за идеями.", "banda": "Читать условия",
        "sec1": "Игры", "games": "игр", "ph": "Поиск игры…",
        "cats": ["Все", "Экшен", "Приключения", "Спокойные", "Стратегия", "Быстрые", "Обучение", "Истории"],
        "sort": ["Новые", "Название"], "sec2": "Проекты", "sec2s": "Не только игры",
        "empty": "Игры с таким названием нет.", "tag": "DOKKAN"},
 "ja": {"nav": ("利用規約", "ゲームを投稿", "開発者"), "foot": "© ガマル・アイマン 2026 · すべてのゲームは無料",
        "h1": "インストールなしで遊べるゲーム", "kick": "今週のゲーム", "cta": "今すぐ遊ぶ",
        "band": "どんなゲームも、どんなアイデアも、どんなスタイルも。見るのは危害だけ。", "banda": "規約を読む",
        "sec1": "ゲーム", "games": "本", "ph": "ゲームを検索…",
        "cats": ["すべて", "アクション", "アドベンチャー", "落ち着き", "ストラテジー", "短時間", "学習", "ストーリー"],
        "sort": ["新しい順", "名前"], "sec2": "プロジェクト", "sec2s": "ゲーム以外",
        "empty": "その名前のゲームはありません。", "tag": "DOKKAN"},
}
CATKEYS = ["all", "action", "adventure", "calm", "strategy", "arcade", "learn", "story"]


DEVLBL = {"ar": "حساب المطور", "en": "Developer", "zh": "开发者", "ru": "Разработчик", "ja": "開発者"}
LOGLBL = {"ar": "السجل", "en": "Log", "zh": "日志", "ru": "Журнал", "ja": "ログ"}
APKLBL = {"ar": "حمّل APK", "en": "Get the APK", "zh": "下载 APK", "ru": "Скачать APK", "ja": "APK をダウンロード"}

WALLT = {"ar": "حائط الشرف", "en": "Honour wall", "zh": "荣誉榜", "ru": "Доска почёта", "ja": "栄誉の壁"}

def lang_dir(l):
    return DIR.get(l, "ltr")

CAT_AR = {"action": "أكشن", "adventure": "مغامرة", "calm": "هادي", "strategy": "استراتيجية", "arcade": "سريعة", "learn": "تعليمي", "story": "حكاية"}
CAT_EN = {"action": "Action", "adventure": "Adventure", "calm": "Calm", "strategy": "Strategy", "arcade": "Quick", "learn": "Learning", "story": "Story"}

STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.6l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.5 6.1 20.6l1.2-6.5L2.5 9.5l6.6-.9z"/></svg>'
def stars(r):
    full = int(round(r))
    on = ('<i class="on">' + STAR + '</i>') * full
    off = ('<i>' + STAR + '</i>') * (5 - full)
    return '<span class="stars">' + on + off + '</span>'

LAT = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
PT_UNIT = {"en": ("min", "Open-ended"), "zh": ("分钟", "不限时"),
           "ru": ("мин", "Без конца"), "ja": ("分", "エンドレス")}
def playtime_txt(g, lang):
    v = g["playtime"]
    if lang == "ar":
        return v
    unit, endless = PT_UNIT.get(lang, PT_UNIT["en"])
    if v == "مفتوح":
        return endless
    nums = re.findall(r"[٠-٩0-9]+", v)
    if not nums:
        return v.translate(LAT)
    n = "".join(str(AR_DIG[c]) if c in AR_DIG else c for c in nums[0])
    return f"{n} {unit}"

def size_txt(g, lang):
    mb = g.get("size_mb") or 0
    if mb >= 1:
        v = (f"{mb:.1f}".rstrip("0").rstrip(".")) if mb < 10 else f"{mb:.0f}"
        if lang == "ar":
            return f"≈ {ad(v)} ميجا"
        return f"≈ {v} МБ" if lang == "ru" else f"≈ {v} MB"
    kb = max(30, int(mb * 1000))
    if lang == "ar":
        return f"≈ {ad(kb)} كيلو"
    return f"≈ {kb} KB"

def head(lang, title, desc, base, canon, og_img=None, extra="", alts=None):
    brand = SITE['name_ar'] if lang == 'ar' else SITE['name_en']
    t = esc(title) if brand in title else f"{esc(title)} | {brand}"
    og = f"{URL}{og_img.lstrip('/')}" if og_img else ""
    alt = canon.replace("/en/", "/") if lang == "en" else canon.replace("/g/", "/en/g/")
    _u = URL.rstrip("/") + "/"
    _map = {"ar": _u, "en": _u + "en/", "zh": _u + "zh/", "ru": _u + "ru/", "ja": _u + "ja/"}
    if alts:
        _map = alts
    hl = "".join(f'<link rel="alternate" hreflang="{k}" href="{esc(v)}">' for k, v in _map.items())
    ogtags = ""
    if og:
        ogtags = (f'<meta property="og:image" content="{esc(og)}">'
                  f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="675">'
                  f'<meta name="twitter:card" content="summary_large_image">')
    return f"""<!doctype html>
<html lang="{lang}" dir="{lang_dir(lang)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canon)}">
{hl}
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


def lp(path, lang, base=""):
    """مسار صفحة بلغة معيّنة، بالنسبة لصفحة قاعدة."""
    return base + ("" if lang == "ar" else lang + "/") + path

def header(lang, base):
    t = I18N[lang]
    up = "../" if lang != "ar" else ""
    nav = (f'<a class="hide-s" href="{lp("wall.html", lang, base)}">{WALLT.get(lang, WALLT["en"])}</a>'
           f'<a class="hide-s" href="{lp("dev.html", lang, base)}">{DEVLBL.get(lang, DEVLBL["en"])}</a>'
           f'<a class="hide-s" href="{lp("terms.html", lang, base)}">{t["nav"][0]}</a>'
           f'<a class="hide-s" href="{lp("submit.html", lang, base)}">{t["nav"][1]}</a>'
           f'<a class="hide-s" href="{lp("about.html", lang, base)}">{t["nav"][2]}</a>')
    langs = "".join(f'<a class="lang" href="{base}{"" if k=="ar" else k+"/"}index.html" hreflang="{k}">{LANGNAME[k]}</a>'
                    for k in LANGS if k != lang)
    name, tag = SITE["name_ar"], t["tag"]
    return f"""<header><div class="wrap bar">
<a class="logo" href="{lp("index.html", lang, base)}">{name}<span>{tag}</span></a>
<nav>{nav}{langs}</nav>
</div></header>
"""

OFLBL = {"ar": "تنزيل للاستخدام أوفلاين", "en": "Save for offline", "zh": "保存以便离线使用",
         "ru": "Сохранить для офлайна", "ja": "オフライン用に保存"}
OFUNIT = {"ar": "ك.ب", "en": "KB", "zh": "KB", "ru": "КБ", "ja": "KB"}
_OFFKB = [0]


def offtxt(lang):
    kb = _OFFKB[0]
    if not kb:
        return OFLBL.get(lang, OFLBL["en"])
    n = str(kb)
    if lang == "ar":
        n = n.translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))
    return f'{OFLBL.get(lang, OFLBL["en"])} — {n} {OFUNIT.get(lang, "KB")}'


def footer(lang, base):
    t = I18N[lang]
    up = "../" if lang != "ar" else ""
    links = (f'<a href="{lp("wall.html", lang, base)}">{WALLT.get(lang, WALLT["en"])}</a>'
             f'<a href="{lp("dev.html", lang, base)}">{DEVLBL.get(lang, DEVLBL["en"])}</a>'
             f'<a href="{lp("terms.html", lang, base)}">{t["nav"][0]}</a><a href="{lp("submit.html", lang, base)}">{t["nav"][1]}</a>'
             f'<a href="{lp("about.html", lang, base)}">{t["nav"][2]}</a>'
             f'<a href="{lp("log.html", lang, base)}">{LOGLBL.get(lang, LOGLBL["en"])}</a>')
    links += "".join(f'<a href="{base}{"" if k=="ar" else k+"/"}index.html" hreflang="{k}">{LANGNAME[k]}</a>' for k in LANGS if k != lang)
    links += f'<a href="#" id="offline">{offtxt(lang)}</a>'
    return (f'<footer><div class="wrap row">{links}<span class="cc">{t["foot"]}</span></div></footer>\n'
            f'<script src="{base}assets/app-{V}.js" defer></script>\n</body></html>\n')


def _log():
    try:
        out = subprocess.run(["git", "-C", B, "log", "--format=%ad|%s", "--date=short"],
                             capture_output=True, text=True, timeout=10).stdout.strip().splitlines()
    except Exception:
        out = []
    days = collections.OrderedDict()
    for line in out:
        if "|" not in line:
            continue
        d, msg = line.split("|", 1)
        days.setdefault(d, []).append(msg)
    return days

def _logpage2(lang):
    base = "" if lang == "ar" else "../"
    days = _log()
    t = I18N[lang]
    title = ("السجل العلني" if lang == "ar" else "Public log") + " — " + SITE["name_ar"]
    rows = []
    n = len(days)
    for i, (d, msgs) in enumerate(days.items()):
        label = f"اليوم {n - i}" if lang == "ar" else f"Day {n - i}"
        items = "".join(f"<li>{esc(m)}</li>" for m in msgs)
        rows.append(f'<section class="sec"><div class="sec-h"><h2>{label}</h2><span>{esc(d)} · {len(msgs)}</span></div><ul class="loglist">{items}</ul></section>')
    intro = ("كل تغيير في المتجر بيتسجل هنا من تاريخ الـcommits نفسه. مفيش تحرير يدوي." if lang == "ar"
             else "Every change to the store is listed here, straight from the commit history. Nothing hand-edited.")
    return (head(lang, title, intro, base, URL + ("log.html" if lang == "ar" else "en/log.html"))
            + header(lang, base)
            + f'<main class="wrap"><h1 class="sec-h" style="margin-top:18px">{esc(t["nav"][0]) if False else ("السجل العلني" if lang == "ar" else "Public log")}</h1>'
            + f'<p style="color:#cfc8bb;max-width:60ch">{esc(intro)}</p>' + "".join(rows) + "</main>"
            + footer(lang, base))

def L(g, lang):
    """نص اللعبة بلغة الصفحة، وبيرجع للإنجليزي لو الترجمة لسه مش موجودة."""
    return g.get(lang) or g["en"]

def game_card(g, lang, base, lazy=True):
    d = L(g, lang)
    cat = (CAT_AR if lang == "ar" else CAT_EN)[g["cat"]]
    rt = ad(f'{g["rating"]:.1f}'.replace(".", "٫")) if lang == "ar" else f'{g["rating"]:.1f}'
    tags = " ".join(d["tags"])
    lz = 'loading="lazy"' if lazy else ''
    return (f'<a class="card" href="{base}{gurl(g, lang)}" data-name="{esc(d["name"])} {esc(d["sub"])}" '
            f'data-tags="{esc(tags)} {esc(d["short"])}" data-cat="{g["cat"]}" data-rating="{g["rating"]}" data-date="{g["released"]}">'
            f'<div class="ph"><img src="{base}covers-{CV}/{g["slug"]}.webp" alt="{esc(d["name"])}" width="720" height="405" '
            f'{lz}></div>'
            f'<div class="b"><h3>{esc(d["name"])}</h3><div class="sub">{esc(d["sub"])}</div>'
            f'<div class="meta"><span id="plays" hidden></span><span>{esc(cat)}</span></div>'
            f'</div></a>')

DEV_CATS = {"action": ("أكشن", "Action"), "puzzle": ("ألغاز", "Puzzle"), "story": ("قصة", "Story"), "quick": ("سريعة", "Quick"), "world": ("عوالم", "World")}

def dev_card(g, lang):
    """كارت لعبة مطوّر منشورة — من غير غلاف، وبيفتح عند المطوّر."""
    cat = DEV_CATS.get(g.get("cat"), ("لعبة", "Game"))[0 if lang == "ar" else 1]
    tag = "من مطوّر" if lang == "ar" else "Community"
    play = "العب" if lang == "ar" else "Play"
    return (f'<a class="card dev" href="{esc(g["url"])}" target="_blank" rel="noopener" '
            f'data-name="{esc(g["title"])} {esc(g.get("dev",""))}" data-tags="{esc(g.get("desc",""))[:120]}" data-cat="dev" data-date="{esc(g.get("at",""))}">'
            f'<div class="ph devph"><span class="devtag">{tag}</span></div>'
            f'<div class="b"><h3>{esc(g["title"])}</h3><div class="sub">{esc(g.get("dev",""))} · {esc(cat)}</div>'
            f'<div class="meta"><span>{play} ↗</span></div></div></a>')

def proj_card(p, lang, base=""):
    d = p["ar"] if lang == "ar" else p["en"]
    return (f'<a class="pcard" style="--ac:{p["accent"]}" href="{esc(p["url"])}" target="_blank" rel="noopener">'
            f'<div class="pc"><img src="{base}pcovers/{p["slug"]}.webp?v={PV}" alt="" width="640" height="360" loading="lazy"></div>'
            f'<div class="tag">{esc(d["tag"])}</div><h3>{esc(d["name"])}</h3><p>{esc(d["short"])}</p></a>')

def home(lang):
    base = "" if lang == "ar" else "../"
    t = I18N[lang]
    f = GAMES[0]
    fd = L(f, lang)
    n = len(GAMES) + len(PUBLISHED)
    if lang == "ar":
        title = "دُكّان — ألعاب ومشاريع جمال أيمن"
        desc = f"متجر ألعاب عربي: {ad(n)} لعبة تلعبها في المتصفح من غير تحميل، ومشاريع جمال أيمن كلها في مكان واحد."
        sec1s = ad(n) + " لعبة"
    elif lang == "en":
        title = "DOKKAN — games and projects by Gamal Ayman"
        desc = f"An Arabic game store: {n} games playable in the browser with nothing to install, and all of Gamal Ayman's projects in one place."
        sec1s = f"{n} games"
    elif lang == "zh":
        title = "DOKKAN — 贾迈勒·艾曼的游戏与项目"
        desc = f"阿拉伯语游戏商店：{n} 个打开就能玩的浏览器游戏，无需安装；还有贾迈勒·艾曼的全部项目。"
        sec1s = f"{n} 个游戏"
    elif lang == "ru":
        title = "DOKKAN — игры и проекты Гамаля Аймана"
        desc = f"Магазин арабских игр: {n} игр прямо в браузере, без установки, и все проекты Гамаля Аймана в одном месте."
        sec1s = f"{n} игр"
    else:
        title = "DOKKAN — ガマル・アイマンのゲームとプロジェクト"
        desc = f"アラビア語のゲームストア：インストール不要で遊べる{n}本のゲームと、ガマル・アイマンのすべてのプロジェクト。"
        sec1s = f"{n} 本"
    h1 = t["h1"]; kick = t["kick"]; cta = t["cta"]
    band_b = SITE["freedom_ar"] if lang == "ar" else SITE["freedom_en"]
    band_s = t["band"]; band_a = t["banda"]
    sec1 = t["sec1"]; ph = t["ph"]
    chips = [(CATKEYS[i], t["cats"][i]) for i in range(len(CATKEYS))]
    sort_opts = [("new", t["sort"][0]), ("name", t["sort"][1])]
    sec2, sec2s = t["sec2"], t["sec2s"]
    empty = t["empty"]
    chip_html = "".join(f'<button class="chip" data-cat="{k}" aria-pressed="{"true" if k == "all" else "false"}">{v}</button>' for k, v in chips)
    sort_html = "".join(f'<option value="{v}">{t}</option>' for v, t in sort_opts)
    cards = "\n".join(game_card(g, lang, base, lazy=(i > 3)) for i, g in enumerate(GAMES))
    if PUBLISHED:
        cards += "\n" + "\n".join(dev_card(g, lang) for g in PUBLISHED)
    projs = "\n".join(proj_card(p, lang, base) for p in PROJ)
    if FEATURED and lang in ("ar", "en"):
        _ft = "مميّز من المطورين" if lang == "ar" else "Featured from developers"
        _until = "لحد" if lang == "ar" else "until"
        feat_html = ('<section class="sec"><div class="sec-h"><h2>' + _ft + '</h2></div><div class="featbox">' +
                     "".join(f'<a href="{esc(f["url"])}" target="_blank" rel="noopener"><b>{esc(f["title"])}</b>'
                             f'<span>{esc(f.get("by",""))} · {_until} {esc(f["until"])}</span></a>' for f in FEATURED) +
                     '</div></section>')
    else:
        feat_html = ""
    schema = json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": SITE["name_ar"], "url": URL,
                         "inLanguage": ["ar", "en"], "publisher": {"@type": "Person", "name": "جمال أيمن"}}, ensure_ascii=False)
    return head(lang, title, desc, base, URL if lang == "ar" else URL + "en/", f"og-{CV}/{f['slug']}.jpg",
                f'<script type="application/ld+json">{schema}</script>') + header(lang, base) + f"""
<main class="wrap">
<a class="hero" href="{base}{gurl(f, lang)}">
<img src="{base}covers-{CV}/{f['slug']}.webp" alt="{esc(fd['name'])}" width="720" height="405" fetchpriority="high">
<div class="ov"><div class="kick">{kick}</div><h1>{esc(fd['name'])}</h1><p>{esc(fd['short'])}</p>
<span class="cta">{cta} ←</span></div></a>

<div class="band"><b>{esc(band_b)}</b><small>{esc(band_s)}</small><a href="{lp("terms.html", lang, base)}">{band_a}</a></div>

<section class="sec" id="games">
<div class="sec-h"><h2>{sec1}</h2><span>{sec1s}</span></div>
<div class="tools">
  <div class="search"><input id="q" type="search" placeholder="{ph}" autocomplete="off" aria-label="{sec1}"></div>
  <select id="sort" aria-label="sort">{sort_html}</select>
</div>
<div class="chips" id="chips">{chip_html}</div>
{feat_html}<div class="grid" id="grid">
{cards}
<div class="empty" id="empty" hidden>{empty}</div>
</div>
</section>

<section class="sec">
<div class="sec-h"><h2>{sec2}</h2><span>{sec2s}</span></div>
<div class="pgrid">{projs}</div>
</section>
</main>
""" + footer(lang, base)

AR_DIG = {c: i for i, c in enumerate("٠١٢٣٤٥٦٧٨٩")}

def short_play(g):
    """أقصر من ٣ دقايق — من وقت اللعب المسجّل، مش تخمين."""
    s = g.get("playtime", "")
    nums = [int("".join(str(AR_DIG[c]) if c in AR_DIG else c for c in m))
            for m in re.findall(r"[٠-٩0-9]+", s)]
    if not nums:
        w = {"دقيقة": 1, "دقيقتين": 2, "دقيقتان": 2, "minute": 1, "minutes": 1, "min": 1}
        for k, v in w.items():
            if k in s:
                nums.append(v)
    if not nums:
        return False
    return max(nums) < 3

GCAT = {
 "ar": CAT_AR, "en": CAT_EN,
 "zh": {"action": "动作", "adventure": "冒险", "calm": "安静", "strategy": "策略", "arcade": "快速", "learn": "学习", "story": "故事"},
 "ru": {"action": "Экшн", "adventure": "Приключение", "calm": "Спокойное", "strategy": "Стратегия", "arcade": "Быстрое", "learn": "Обучение", "story": "История"},
 "ja": {"action": "アクション", "adventure": "冒険", "calm": "静か", "strategy": "戦略", "arcade": "短時間", "learn": "学習", "story": "物語"},
}

GT = {
 "ar": dict(rsum="تقييم اللاعبين: {avg} من ٥ — {n} تقييم", rpick="اختار عدد النجوم الأول.", rok="شكرًا — التقييم اتسجل.", rerr="مقدرناش نسجل التقييم دلوقتي. جرّب بعد شوية.", roff="مفيش اتصال. جرّب تاني.", meta=("التصنيف", "وقت اللعب", "الحجم", "أوفلاين"), play="العب دلوقتي", dl="حمّل APK",
   back="→ كل الألعاب", shots="من جوّه اللعبة", more="شوف كمان",
   note="اللعبة بتفتح في المتصفح — مفيش تحميل ولا حساب.",
   apkn="نسخة APK للتثبيت — {sz}، وتشتغل أوفلاين.",
   bad="اللي مش حلو فيها: ", short="أقصر من ٣ دقايق",
   rtitle="تقييم اللاعبين", rnone="لسه محدش قيّم اللعبة.", raria="قيّم اللعبة من ٥",
   rph="ملاحظتك (اختياري)", rsend="ابعت التقييم"),
 "en": dict(rsum="Players: {avg} of 5 — {n} ratings", rpick="Pick a star rating first.", rok="Thanks — your rating is in.", rerr="Could not save the rating. Try again in a bit.", roff="No connection. Try again.", meta=("Category", "Play time", "Size", "Offline"), play="Play now", dl="Download APK",
   back="→ All games", shots="From inside the game", more="More games",
   note="The game opens in the browser — no download, no account.",
   apkn="An APK to install — {sz}, works offline.",
   bad="What's not great: ", short="Under 3 minutes",
   rtitle="Player ratings", rnone="Nobody has rated this game yet.", raria="Rate the game out of 5",
   rph="Your note (optional)", rsend="Send rating"),
 "zh": dict(rsum="玩家评分：{avg} / 5 — {n} 个评价", rpick="先选星级。", rok="谢谢，评分已经记下了。", rerr="这次没能记下评分，过一会儿再试。", roff="没有网络，再试一次。", meta=("分类", "游戏时长", "大小", "离线"), play="现在开玩", dl="下载 APK",
   back="→ 全部游戏", shots="游戏里的画面", more="还有这些",
   note="游戏直接在浏览器里打开，不用下载，也不用账号。",
   apkn="APK 安装版 — {sz}，可以离线玩。",
   bad="不足之处：", short="不到三分钟",
   rtitle="玩家评分", rnone="还没有人给这个游戏打分。", raria="给游戏打分，满分五分",
   rph="你的评语（可选）", rsend="提交评分"),
 "ru": dict(rsum="Оценки: {avg} из 5 — {n}", rpick="Сначала выбери звёзды.", rok="Спасибо — оценка записана.", rerr="Не удалось сохранить оценку. Попробуй позже.", roff="Нет связи. Попробуй ещё.", meta=("Жанр", "Время игры", "Размер", "Офлайн"), play="Играть", dl="Скачать APK",
   back="→ Все игры", shots="Из самой игры", more="Ещё игры",
   note="Игра открывается в браузере — без загрузки и без аккаунта.",
   apkn="APK для установки — {sz}, работает офлайн.",
   bad="Что не очень: ", short="Меньше трёх минут",
   rtitle="Оценки игроков", rnone="Игру ещё никто не оценил.", raria="Оцени игру от 1 до 5",
   rph="Твой комментарий (необязательно)", rsend="Отправить оценку"),
 "ja": dict(rsum="評価：5点中 {avg} — {n} 件", rpick="先に星を選んでください。", rok="ありがとうございます。評価を記録しました。", rerr="評価を保存できませんでした。少し後で試してください。", roff="つながりません。もう一度。", meta=("ジャンル", "プレイ時間", "サイズ", "オフライン"), play="今すぐ遊ぶ", dl="APK をダウンロード",
   back="→ すべてのゲーム", shots="ゲームの中から", more="こちらもどうぞ",
   note="ブラウザで開くだけで遊べます。ダウンロードもアカウントも要りません。",
   apkn="インストール用の APK — {sz}、オフラインで動きます。",
   bad="いまいちなところ：", short="3分未満",
   rtitle="プレイヤーの評価", rnone="まだ誰も評価していません。", raria="5点満点で評価",
   rph="ひとこと（任意）", rsend="評価を送る"),
}

def gurl(g, lang):
    """مسار صفحة اللعبة بالنسبة لجذر الموقع."""
    return ("g/" if lang == "ar" else lang + "/g/") + g["slug"] + ".html"

def game_page(g, lang):
    base = "../" if lang == "ar" else "../../"
    d = L(g, lang)
    t = GT[lang]
    cat = GCAT[lang][g["cat"]]
    canon = URL + gurl(g, lang)
    size = size_txt(g, lang)
    OFFV = {"ar": "أيوه بعد التنزيل", "en": "Yes, after download",
            "zh": "可，下载后离线玩", "ru": "Да, после загрузки",
            "ja": "はい（ダウンロード後）"}.get(lang, "Yes, after download")
    off = OFFV
    meta = [(t["meta"][0], cat), (t["meta"][1], playtime_txt(g, lang)), (t["meta"][2], size), (t["meta"][3], off)]
    meta_html = "".join(f'<span>{esc(k)}: {esc(v)}</span>' for k, v in meta)
    shot_file = os.path.join(B, "shots", g["slug"] + "-1.webp")
    shots_html = (f'<img src="{base}shots/{g["slug"]}-1.webp" alt="{esc(d["name"])}" loading="lazy" width="720" height="405">'
                  if os.path.exists(shot_file) else "")
    tags = "".join(f'<span>{esc(x)}</span>' for x in d["tags"])
    tl = []
    if d.get("bad"):
        tl.append(t["bad"] + d["bad"])
    if short_play(g):
        tl.append(t["short"])
    twolines = ('<ul class="honest">' + "".join(f"<li>{esc(x)}</li>" for x in tl) + "</ul>") if tl else ""
    apk = ""
    apk_note = ""
    if g.get("apk"):
        sz = (f'{ad(g.get("apk_mb", ""))} ميجا' if lang == "ar" else
              (f'{g.get("apk_mb", "")} МБ' if lang == "ru" else f'{g.get("apk_mb", "")} MB'))
        apk = f'<a class="btn s" href="{esc(g["apk"])}" rel="noopener">{t["dl"]} <small>{sz}</small></a>'
        apk_note = f'<div class="note">{esc(t["apkn"].format(sz=sz))}</div>'
    ratebox = (f'<section class="rate" data-g="{g["slug"]}" data-t-sum="{esc(t["rsum"])}"'
               f' data-t-none="{esc(t["rnone"])}" data-t-pick="{esc(t["rpick"])}"'
               f' data-t-ok="{esc(t["rok"])}" data-t-err="{esc(t["rerr"])}" data-t-off="{esc(t["roff"])}">'
               f'<h2>{t["rtitle"]}</h2>'
               f'<p class="rate-line" id="rate-line">{t["rnone"]}</p>'
               f'<div class="stars-show" id="stars-show" hidden></div>'
               f'<div class="stars" role="group" aria-label="{esc(t["raria"])}">'
               + "".join(f'<button type="button" data-s="{i}" aria-label="{i}/5">★</button>' for i in range(1, 6)) +
               f'</div>'
               f'<textarea id="rate-text" maxlength="600" rows="2" placeholder="{esc(t["rph"])}"></textarea>'
               f'<button type="button" class="btn s" id="rate-send">{t["rsend"]}</button>'
               f'<p class="rate-msg" id="rate-msg" hidden></p></section>')
    rel = [x for x in GAMES if x["cat"] == g["cat"] and x["slug"] != g["slug"]][:4]
    if len(rel) < 3:
        rel += [x for x in GAMES if x["slug"] != g["slug"] and x not in rel][:3 - len(rel)]
    rel_html = "\n".join(game_card(x, lang, base) for x in rel)
    others = [x for x in GAMES if x["slug"] != g["slug"]]
    alt = [g["en"]["name"] if lang == "ar" else g["ar"]["name"]]
    schema = json.dumps({"@context": "https://schema.org", "@type": "VideoGame", "name": d["name"],
                         "alternateName": alt[0],
                         "description": d["long"], "url": canon, "image": f"{URL}og-{CV}/{g['slug']}.jpg",
                         "genre": cat, "applicationCategory": "Game", "operatingSystem": "Any (browser)",
                         "inLanguage": LANGS, "author": {"@type": "Person", "name": "جمال أيمن"},
                         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EGP",
                                    "availability": "https://schema.org/InStock"}}, ensure_ascii=False)
    alts = {k: URL + gurl(g, k) for k in LANGS}
    return head(lang, f'{d["name"]} — {d["sub"]}', d["short"], base, canon, f'og-{CV}/{g["slug"]}.jpg',
                f'<script type="application/ld+json">{schema}</script>', alts) + header(lang, base) + f"""
<main class="wrap">
<a class="back" href="{lp("index.html", lang, base)}">{t["back"]}</a>
<div class="cover"><img src="{base}covers-{CV}/{g['slug']}.webp" alt="{esc(d['name'])}" width="720" height="405"></div>
<div class="dhead"><h1>{esc(d['name'])}</h1><div class="sub">{esc(d['sub'])}</div></div>
<p class="oneline">{esc(d['short'])}</p>
{f'<div class="shots top">{shots_html}</div>' if shots_html else ''}
<div class="meta">{meta_html}</div>
<p class="lead">{esc(d['long'])}</p>
<div class="actions">{f'<a class="btn p" href="{esc(g["url"])}" rel="noopener">{t["play"]} ←</a>' if g.get('url') else ''}{apk}</div>
<div class="note">{t["note"]}</div>
{apk_note}
<div class="tags">{tags}</div>
{twolines}
{ratebox}

<section class="sec"><div class="sec-h"><h2>{t["more"]}</h2></div><div class="grid">{rel_html}</div></section>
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

def _terms2(lang):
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
{_extra_terms(lang)}</main>""" + footer(lang, base)

PUB_AR = ("شروط النشر", [
  "التقديم بفلوس؟ لأ. التقديم مجاني، والنشر مجاني، ومفيش أي حاجة بتتباع في المتجر.",
  "كل لعبة بتتراجع قبل النشر. المراجعة بتبص على الضرر والحقوق بس — مش على الفكرة ولا الأسلوب.",
  "لازم كل الأصول (صور، مزيكا، خطوط، كود) تكون من حقّك تنشرها.",
  "إنت المسؤول عن لعبتك قانونيًا، والمتجر بيشيلها لو اتطلب منه قانونيًا.",
  "المتجر ممكن يرفض لعبة فيها ضرر، أو يشيل لعبة منشورة لو ظهر ضرر بعد النشر.",
])
PUB_EN = ("Publishing terms", [
  "Paying to submit? No. Submission is free, publishing is free, and nothing is sold in the store.",
  "Every game is reviewed before publishing. The review looks at harm and rights only — never at the idea or the style.",
  "Every asset (images, music, fonts, code) must be yours to publish.",
  "You are legally responsible for your game, and the store removes it if legally required.",
  "The store may refuse a game that causes harm, or remove a published game if harm shows up later.",
])
PTS_AR = ("نظام النقاط", [
  "النقاط حبر على ورق جوّه المتجر: بتتجمع من نشاطك (زي تقديم لعبة)، وبتتصرف على مميزات جوّه المتجر (فتحة تقديم إضافية، تمييز لعبة أسبوع).",
  "مالهاش أي قيمة نقدية، ومينفعش تشتريها بفلوس، ومينفعش تسحبها، ومينفعش تحوّلها لمستخدم تاني.",
  "مش عملة، ومش أصل مالي، ومفيش أي وعد بتحويلها لحاجة برّه المتجر.",
  "المتجر ممكن يعدّل أسعار المميزات أو يوقفها، والنقاط اللي معاك بتفضل ظاهرة في حسابك.",
])
PTS_EN = ("Points", [
  "Points are ink on paper inside the store: you collect them from activity (such as submitting a game) and spend them on perks inside the store (an extra submission slot, featuring a game for a week).",
  "They have no cash value, cannot be bought with money, cannot be withdrawn, and cannot be transferred to another user.",
  "They are not a currency and not a financial asset, and there is no promise of converting them into anything outside the store.",
  "The store may change perk prices or stop offering them; the points you hold stay visible in your account.",
])

def _extra_terms(lang):
    pairs = [PUB_AR, PTS_AR] if lang == "ar" else [PUB_EN, PTS_EN]
    return "".join(f"<h2>{h}</h2><ul>" + "".join(f"<li>{x}</li>" for x in ps) + "</ul>" for h, ps in pairs)

def _submit2(lang):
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
<p class="date">الاستقبال مفتوح: ابعت لعبتك من الفورم تحت، وكل لعبة بتعدّي على مراجعة قبل النشر.</p>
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
<h2>الاستقبال</h2>
<form id="subform" class="subform">
  <div class="field"><label for="s-title">اسم اللعبة</label><input id="s-title" maxlength="60" required></div>
  <div class="field"><label for="s-url">لينك اللعب (https)</label><input id="s-url" type="url" dir="ltr" placeholder="https://" required></div>
  <div class="field"><label for="s-desc">وصف اللعبة</label><textarea id="s-desc" rows="4" maxlength="600" required placeholder="إيه اللعبة، وإزاي بتتلعب، ووقت اللعب التقريبي."></textarea></div>
  <div class="field"><label for="s-cat">التصنيف</label><select id="s-cat"><option value="action">أكشن</option><option value="puzzle">ألغاز</option><option value="story">قصة</option><option value="quick">سريعة</option><option value="world">عوالم</option></select></div>
  <label class="chk"><input type="checkbox" id="s-rights"> <span>اللعبة والأصول كلها من حقّي، ومفيش فيها ضرر، وأنا مسؤول عنها.</span></label>
  <button type="submit" class="btn s">ابعت اللعبة</button>
  <p class="rate-msg" id="s-msg" hidden></p>
  <p class="note">لازم يكون عندك حساب مطوّر. <a href="dev.html">افتح حساب</a> — مجاني، والنقاط اللي بتتجمع حبر على ورق جوّه المتجر بس.</p>
</form>
<p class="note">مفيش رسوم، ومفيش حاجة بتتباع في المتجر.</p>
<div class="soon"><button type="button" class="btn s" disabled>اعمل نسختك</button><span>قريبًا</span></div>
<p class="note">مفيش رسوم، ومفيش حاجة بتتباع في المتجر.</p>
</main>"""
    else:
        body = f"""
<main class="wrap prose"><h1>Submit a game</h1>
<p class="date">Intake is open: send your game with the form below, and every game is reviewed before it is published.</p>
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
<h2>Intake</h2>
<form id="subform" class="subform">
  <div class="field"><label for="s-title">Game name</label><input id="s-title" maxlength="60" required></div>
  <div class="field"><label for="s-url">Play link (https)</label><input id="s-url" type="url" dir="ltr" placeholder="https://" required></div>
  <div class="field"><label for="s-desc">About the game</label><textarea id="s-desc" rows="4" maxlength="600" required placeholder="What it is, how it plays, and a rough play time."></textarea></div>
  <div class="field"><label for="s-cat">Category</label><select id="s-cat"><option value="action">Action</option><option value="puzzle">Puzzle</option><option value="story">Story</option><option value="quick">Quick</option><option value="world">World</option></select></div>
  <label class="chk"><input type="checkbox" id="s-rights"> <span>The game and every asset are mine to publish, nothing in it causes harm, and I am responsible for it.</span></label>
  <button type="submit" class="btn s">Send the game</button>
  <p class="rate-msg" id="s-msg" hidden></p>
  <p class="note">You need a developer account. <a href="dev.html">Create one</a> — free, and the points you collect are ink on paper inside the store only.</p>
</form>
<p class="note">No fees, and nothing is sold in the store.</p>
<p class="note">No fees, and nothing is sold in the store.</p>
</main>"""
    return head(lang, title, desc, base, canon) + header(lang, base) + body + footer(lang, base)

def _about2(lang):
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


WALLTX = {
 "ar": ("حائط الشرف", "أعلى نتيجة في كل لعبة. بتتصفّر كل أسبوع، والأسبوع الجديد بيبدأ من الأول.",
        "اللعبة", "أعلى نتيجة", "تحدَّ الرقم", "مفيش نتيجة الأسبوع ده"),
 "en": ("Honour wall", "The top score in every game. It resets every week, and the new week starts from zero.",
        "Game", "Top score", "Beat it", "No score yet this week"),
}

def _wallpage2(lang):
    base = "" if lang == "ar" else "../"
    t = I18N[lang]
    wt = WALLTX.get(lang, WALLTX["en"])
    rows = []
    for g in GAMES:
        if not g.get("url") and not g.get("apk"):
            continue
        d = L(g, lang)
        if not g.get("url"):
            rows.append(
                f'<tr data-g="{g["slug"]}" data-apk="1">'
                f'<td><a href="{base}{gurl(g, lang)}">{esc(d["name"])}</a></td>'
                f'<td class="sc none">—</td>'
                f'<td><a class="chal" href="{esc(g["apk"])}" rel="noopener">{APKLBL.get(lang, APKLBL["en"])}</a></td></tr>')
            continue
        rows.append(
            f'<tr data-g="{g["slug"]}" data-url="{esc(g["url"])}">'
            f'<td><a href="{base}{gurl(g, lang)}">{esc(d["name"])}</a></td>'
            f'<td class="sc none">—</td>'
            f'<td><a class="chal" href="{esc(g["url"])}" hidden>{esc(wt[4])}</a></td></tr>')
    canon = URL + ("" if lang == "ar" else "en/") + "wall.html"
    body = f'''<main class="wrap" id="wall">
<h1 class="sec-h" style="margin-top:18px">{esc(wt[0])}</h1>
<p class="kick" style="margin:6px 0 14px">{esc(wt[1])}</p>
<table class="walltab"><thead><tr><th>{esc(wt[2])}</th><th>{esc(wt[3])}</th><th></th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table>
<noscript><p class="kick">JS مطلوب لعرض النتايج.</p></noscript>
</main>'''
    return head(lang, wt[0], wt[1], base, canon) + header(lang, base) + body + footer(lang, base)

_pack = ["./index.html"]
try:
    for _n in sorted(os.listdir(os.path.join(B, "g"))):
        if _n.endswith(".html"):
            _pack.append("./g/" + _n)
    for _d in ("covers-" + CV, "shots"):
        _p = os.path.join(B, _d)
        if os.path.isdir(_p):
            for _n in sorted(os.listdir(_p)):
                if _n.endswith(".webp"):
                    _pack.append("./" + _d + "/" + _n)
    for _n in ("ruqa.html", "maktabati.html"):
        if os.path.exists(os.path.join(B, _n)):
            _pack.append("./" + _n)
except Exception:
    pass
try:
    _OFFKB[0] = max(1, round(sum(os.path.getsize(os.path.join(B, u[2:])) for u in _pack) / 1024))
except Exception:
    _OFFKB[0] = 0
_sw = open(os.path.join(B, "sw.tpl.js"), encoding="utf-8").read().replace("__V__", V).replace("__PACK__", json.dumps(_pack))
open(os.path.join(B, "sw.js"), "w", encoding="utf-8").write(_sw)


DEVTX = {
 "ar": dict(title="حساب المطور", kick="سجّل، قدّم ألعابك، وتابع لعبها وتقييماتها — وكسب نقاط تصرفها على مميزات جوّه المتجر.",
   login="دخول", reg="حساب جديد", name="الاسم", email="البريد", pw="كلمة السر (٨ حروف على الأقل)",
   send="كمّل", out="خروج", pts="نقاطك", slots="فتحات التقديم", subs="تقديماتك", none="مفيش تقديمات لسه.",
   ledger="سجل النقاط", spend="اصرف نقاطك", slot="فتحة تقديم إضافية", feat="تمييز لعبة أسبوع",
   submit="قدّم لعبة", points_note="النقاط حبر على ورق جوّه المتجر: مفيش تحويل، مفيش شراء، مفيش سحب، ومالهاش أي قيمة نقدية."),
 "en": dict(title="Developer account", kick="Sign up, submit your games, follow their plays and ratings — and earn points you spend on perks inside the store.",
   login="Sign in", reg="Create account", name="Name", email="Email", pw="Password (8+ characters)",
   send="Continue", out="Sign out", pts="Your points", slots="Submission slots", subs="Your submissions", none="No submissions yet.",
   ledger="Points history", spend="Spend points", slot="Extra submission slot", feat="Feature a game for a week",
   submit="Submit a game", points_note="Points are ink on paper inside the store: no transfers, no buying, no withdrawal, and no cash value of any kind."),
}

def _devpage2(lang):
    base = "" if lang == "ar" else "../"
    t = DEVTX.get(lang, DEVTX["en"])
    canon = URL + ("" if lang == "ar" else "en/") + "dev.html"
    body = f'''<main class="wrap prose" id="dev">
<h1>{esc(t["title"])}</h1>
<p class="kick">{esc(t["kick"])}</p>

<div id="dev-auth">
  <div class="tabs"><button type="button" class="tab on" data-m="login">{esc(t["login"])}</button><button type="button" class="tab" data-m="reg">{esc(t["reg"])}</button></div>
  <div class="field" id="f-name" hidden><label for="d-name">{esc(t["name"])}</label><input id="d-name" autocomplete="name"></div>
  <div class="field"><label for="d-email">{esc(t["email"])}</label><input id="d-email" type="email" autocomplete="email" dir="ltr"></div>
  <div class="field"><label for="d-pass">{esc(t["pw"])}</label><input id="d-pass" type="password" autocomplete="current-password" dir="ltr"></div>
  <button type="button" class="btn s" id="d-go">{esc(t["send"])}</button>
  <p class="rate-msg" id="d-msg" hidden></p>
</div>

<div id="dev-panel" hidden>
  <div class="devtop"><b id="d-hello"></b><button type="button" class="btn s" id="d-out">{esc(t["out"])}</button></div>
  <div class="devstats"><div><span class="k">{esc(t["pts"])}</span><span class="v" id="d-points">—</span></div>
      <div><span class="k">{esc(t["slots"])}</span><span class="v" id="d-slots">—</span></div></div>
  <h2>{esc(t["subs"])}</h2>
  <ul class="sublist" id="d-subs"><li class="none">{esc(t["none"])}</li></ul>
  <p><a class="btn s" href="{lp("submit.html", lang, base)}">{esc(t["submit"])}</a></p>
  <h2>{esc(t["spend"])}</h2>
  <div class="spendrow">
    <button type="button" class="btn s" data-buy="slot">{esc(t["slot"])} · <span id="p-slot">40</span></button>
    <button type="button" class="btn s" disabled data-buy="feature">{esc(t["feat"])} · <span id="p-feat">60</span> — {"قريبًا" if lang == "ar" else "soon"}</button>
  </div>
  <p class="rate-msg" id="d-spendmsg" hidden></p>
  <h2>{esc(t["ledger"])}</h2>
  <ul class="ledger" id="d-ledger"></ul>
  <p class="note">{esc(t["points_note"])}</p>
</div>
</main>'''
    return head(lang, t["title"], t["kick"], base, canon) + header(lang, base) + body + footer(lang, base)


ADMTX = {
 "ar": dict(title="مراجعة التقديمات", kick="بمفتاح الإدارة بس. الطابور، والموافقة أو الرفض بسبب مكتوب.",
   key="مفتاح الإدارة", go="افتح الطابور", pending="في الانتظار", done="اتحسمت",
   approve="موافقة", reject="رفض", reason="سبب الرفض (بيتبعت للمطور)", none="مفيش تقديمات في الانتظار.",
   note="الموافقة بتخلي اللعبة تظهر في المتجر بعد البيلد الجاي، وبتدي المطور +٥٠ نقطة."),
 "en": dict(title="Review submissions", kick="Admin key only. The queue, and approve or reject with a written reason.",
   key="Admin key", go="Open the queue", pending="Waiting", done="Decided",
   approve="Approve", reject="Reject", reason="Reason (shown to the developer)", none="Nothing waiting.",
   note="Approving makes the game appear in the store on the next build, and gives the developer +50 points."),
}


def _alts(path, lang):
    return {k: URL + lp(path, k) for k in LANGS}

def terms(lang):
    if lang in ("ar", "en"):
        return _terms2(lang)
    t = P6[lang]
    base = "../"
    blocks = t["terms"]
    body = ""
    for h, ps in blocks:
        body += f"<h2>{h}</h2><p>{ps[0]}</p>"
        if len(ps) > 1:
            body += "<ul>" + "".join(f"<li>{p}</li>" for p in ps[1:]) + "</ul>"
    for h, ps in (t["pub"], t["pts"]):
        body += f"<h2>{h}</h2><ul>" + "".join(f"<li>{x}</li>" for x in ps) + "</ul>"
    box = SITE["freedom_en"]
    return (head(lang, t["terms_title"], t["terms_desc"], base, URL + lp("terms.html", lang), alts=_alts("terms.html", lang))
            + header(lang, base)
            + f'<main class="wrap prose"><h1>{t["terms_title"]}</h1><p class="date">{t["terms_date"]}</p>'
              f'<div class="box"><b>{esc(box)}</b></div>{body}</main>'
            + footer(lang, base))

def submit(lang):
    if lang in ("ar", "en"):
        return _submit2(lang)
    t = P6[lang]
    base = "../"
    cats = "".join(f'<option value="{k}">{v}</option>' for k, v in t["cats"])
    rules = "".join(f"<li>{x}</li>" for x in t["rules"])
    needs = "".join(f"<li>{x}</li>" for x in t["needs"])
    body = f"""<main class="wrap prose"><h1>{t["submit_title"]}</h1>
<p class="date">{t["submit_date"]}</p>
<p>{t["submit_p1"]}</p>
<h2>{t["rules_h"]}</h2><ul>{rules}</ul>
<h2>{t["needs_h"]}</h2><ul>{needs}</ul>
<h2>{t["intake_h"]}</h2>
<form id="subform" class="subform">
  <div class="field"><label for="s-title">{t["f_title"]}</label><input id="s-title" maxlength="60" required></div>
  <div class="field"><label for="s-url">{t["f_url"]}</label><input id="s-url" type="url" dir="ltr" placeholder="https://" required></div>
  <div class="field"><label for="s-desc">{t["f_desc"]}</label><textarea id="s-desc" rows="4" maxlength="600" required placeholder="{t["f_ph"]}"></textarea></div>
  <div class="field"><label for="s-cat">{t["f_cat"]}</label><select id="s-cat">{cats}</select></div>
  <label class="chk"><input type="checkbox" id="s-rights"> <span>{t["chk"]}</span></label>
  <button type="submit" class="btn s">{t["send"]}</button>
  <p class="rate-msg" id="s-msg" hidden></p>
  <p class="note">{t["note_acc"]} <a href="dev.html">{t["note_acc_link"]}</a> {t["note_acc2"]}</p>
</form>
<p class="note">{t["note_free"]}</p>
<div class="soon"><button type="button" class="btn s" disabled>{t["soon_btn"]}</button><span>{t["soon"]}</span></div>
</main>"""
    return (head(lang, t["submit_title"], t["submit_desc"], base, URL + lp("submit.html", lang), alts=_alts("submit.html", lang))
            + header(lang, base) + body + footer(lang, base))

def about(lang):
    if lang in ("ar", "en"):
        return _about2(lang)
    t = P6[lang]
    base = "../"
    links = ("<ul>"
             '<li><a href="https://github.com/gamal215" target="_blank" rel="noopener">GitHub — gamal215</a></li>'
             '<li><a href="https://gamal-ayman.itch.io/" target="_blank" rel="noopener">itch.io — gamal-ayman</a></li>'
             '<li><a href="https://www.wattpad.com/user/GamalAymanArabic" target="_blank" rel="noopener">Wattpad — GamalAymanArabic</a></li>'
             f'<li><a href="https://gamal215.github.io/projects/" target="_blank" rel="noopener">{t["store_link"]}</a></li>'
             "</ul>")
    p3 = t["about_p3"].format(terms=f'<a href="terms.html">{t["terms_link"]}</a>')
    body = f"""<main class="wrap prose"><h1>{t["about_title"]}</h1>
<p class="date">{t["about_date"]}</p>
<p>{t["about_p1"]}</p>
<p>{t["about_p2"]}</p>
<h2>{t["elsewhere_h"]}</h2>
{links}
<h2>{t["store_h"]}</h2>
<p>{p3}</p>
</main>"""
    return (head(lang, t["about_title"], t["about_desc"], base, URL + lp("about.html", lang), alts=_alts("about.html", lang))
            + header(lang, base) + body + footer(lang, base))

def wallpage(lang):
    if lang in ("ar", "en"):
        return _wallpage2(lang)
    t = P6[lang]
    base = "../"
    wt = t["wall"]
    rows = []
    for g in GAMES:
        if not g.get("url") and not g.get("apk"):
            continue
        d = L(g, lang)
        if not g.get("url"):
            rows.append(f'<tr data-g="{g["slug"]}" data-apk="1"><td><a href="{base}{gurl(g, lang)}">{esc(d["name"])}</a></td>'
                        f'<td class="sc none">—</td>'
                        f'<td><a class="chal" href="{esc(g["apk"])}" rel="noopener">{t["apk_btn"]}</a></td></tr>')
            continue
        rows.append(f'<tr data-g="{g["slug"]}" data-url="{esc(g["url"])}"><td><a href="{base}{gurl(g, lang)}">{esc(d["name"])}</a></td>'
                    f'<td class="sc none">—</td><td><a class="chal" href="{esc(g["url"])}" hidden>{esc(wt[4])}</a></td></tr>')
    body = f"""<main class="wrap" id="wall">
<h1 class="sec-h" style="margin-top:18px">{wt[0]}</h1>
<p class="kick" style="margin:6px 0 14px">{wt[1]}</p>
<table class="walltab"><thead><tr><th>{wt[2]}</th><th>{wt[3]}</th><th></th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table>
<noscript><p class="kick">{t["js_note"]}</p></noscript>
</main>"""
    return (head(lang, wt[0], wt[1], base, URL + lp("wall.html", lang), alts=_alts("wall.html", lang))
            + header(lang, base) + body + footer(lang, base))

def logpage(lang):
    if lang in ("ar", "en"):
        return _logpage2(lang)
    t = P6[lang]
    base = "../"
    days = _log()
    n = len(days)
    rows = []
    for i, (d, msgs) in enumerate(days.items()):
        items = "".join(f"<li>{esc(m)}</li>" for m in msgs)
        rows.append(f'<section class="sec"><div class="sec-h"><h2>{t["day"].format(n - i)}</h2><span>{esc(d)} · {len(msgs)}</span></div><ul class="loglist">{items}</ul></section>')
    return (head(lang, t["log_title"], t["log_intro"], base, URL + lp("log.html", lang), alts=_alts("log.html", lang))
            + header(lang, base)
            + f'<main class="wrap"><h1 class="sec-h" style="margin-top:18px">{t["log_title"]}</h1>'
              f'<p style="color:#cfc8bb;max-width:60ch">{esc(t["log_intro"])}</p>' + "".join(rows) + "</main>"
            + footer(lang, base))

def devpage(lang):
    if lang in ("ar", "en"):
        return _devpage2(lang)
    t = P6[lang]["dev"]
    base = "../"
    soon = "即将推出" if lang == "zh" else ("Скоро" if lang == "ru" else "近日公開")
    body = f'''<main class="wrap prose" id="dev">
<h1>{esc(t["title"])}</h1>
<p class="kick">{esc(t["kick"])}</p>
<div id="dev-auth">
  <div class="tabs"><button type="button" class="tab on" data-m="login">{esc(t["login"])}</button><button type="button" class="tab" data-m="reg">{esc(t["reg"])}</button></div>
  <div class="field" id="f-name" hidden><label for="d-name">{esc(t["name"])}</label><input id="d-name" autocomplete="name"></div>
  <div class="field"><label for="d-email">{esc(t["email"])}</label><input id="d-email" type="email" autocomplete="email" dir="ltr"></div>
  <div class="field"><label for="d-pass">{esc(t["pw"])}</label><input id="d-pass" type="password" autocomplete="current-password" dir="ltr"></div>
  <button type="button" class="btn s" id="d-go">{esc(t["send"])}</button>
  <p class="rate-msg" id="d-msg" hidden></p>
</div>
<div id="dev-panel" hidden>
  <div class="devtop"><b id="d-hello"></b><button type="button" class="btn s" id="d-out">{esc(t["out"])}</button></div>
  <div class="devstats"><div><span class="k">{esc(t["pts"])}</span><span class="v" id="d-points">—</span></div>
      <div><span class="k">{esc(t["slots"])}</span><span class="v" id="d-slots">—</span></div></div>
  <h2>{esc(t["subs"])}</h2>
  <ul class="sublist" id="d-subs"><li class="none">{esc(t["none"])}</li></ul>
  <p><a class="btn s" href="submit.html">{esc(t["submit"])}</a></p>
  <h2>{esc(t["spend"])}</h2>
  <div class="spendrow">
    <button type="button" class="btn s" data-buy="slot">{esc(t["slot"])} · <span id="p-slot">40</span></button>
    <button type="button" class="btn s" disabled data-buy="feature">{esc(t["feat"])} · <span id="p-feat">60</span> — {soon}</button>
  </div>
  <p class="rate-msg" id="d-spendmsg" hidden></p>
  <h2>{esc(t["ledger"])}</h2>
  <ul class="ledger" id="d-ledger"></ul>
  <p class="note">{esc(t["points_note"])}</p>
</div>
</main>'''
    return (head(lang, t["title"], t["kick"], base, URL + lp("dev.html", lang), alts=_alts("dev.html", lang))
            + header(lang, base) + body + footer(lang, base))

def adminpage(lang):
    base = "" if lang == "ar" else "../"
    t = ADMTX.get(lang, ADMTX["en"])
    canon = URL + ("" if lang == "ar" else "en/") + "admin.html"
    body = f'''<main class="wrap prose" id="admin">
<h1>{esc(t["title"])}</h1>
<p class="kick">{esc(t["kick"])}</p>
<div class="field"><label for="a-key">{esc(t["key"])}</label><input id="a-key" type="password" dir="ltr" autocomplete="off"></div>
<button type="button" class="btn s" id="a-go">{esc(t["go"])}</button>
<p class="rate-msg" id="a-msg" hidden></p>
<h2>{esc(t["pending"])}</h2>
<ul class="sublist" id="a-pending"><li class="none">—</li></ul>
<h2>{esc(t["done"])}</h2>
<ul class="sublist" id="a-done"><li class="none">—</li></ul>
<p class="note">{esc(t["note"])}</p>
</main>'''
    return head(lang, t["title"], t["kick"], base, canon) + header(lang, base) + body + footer(lang, base)

def write(path, s):
    p = os.path.join(B, path)
    d = os.path.dirname(p)
    if d:
        os.makedirs(d, exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)

write("index.html", home("ar"))
write("en/index.html", home("en"))
for _l in ("zh", "ru", "ja"):
    write(f"{_l}/index.html", home(_l))
for g in GAMES:
    for _l in LANGS:
        write(gurl(g, _l), game_page(g, _l))
for _l in LANGS:
    write(lp("terms.html", _l), terms(_l))
    write(lp("submit.html", _l), submit(_l))
    write(lp("dev.html", _l), devpage(_l))
    write(lp("wall.html", _l), wallpage(_l))
    write(lp("log.html", _l), logpage(_l))
    write(lp("about.html", _l), about(_l))
write("admin.html", adminpage("ar"))
write("en/admin.html", adminpage("en"))

urls = ["", "terms.html", "submit.html", "about.html", "en/", "en/terms.html", "en/submit.html", "en/about.html"]
urls += [gurl(g, _l) for g in GAMES for _l in LANGS]
urls = list(urls) + [lp(p, _l) for _l in LANGS for p in ("terms.html", "submit.html", "about.html", "wall.html", "dev.html", "log.html")]
urls += ["zh/index.html", "ru/index.html", "ja/index.html"]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in urls:
    sm.append(f"<url><loc>{URL}{u}</loc><changefreq>weekly</changefreq></url>")
sm.append("</urlset>")
write("sitemap.xml", "\n".join(sm))
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {URL}sitemap.xml\n")
write("assets/icon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#0b0c0f"/><path d="M18 20h28v7H18zm5 12h18v7H23z" fill="#e0bd85"/><circle cx="32" cy="49" r="4.5" fill="#c9663c"/></svg>')
print("pages:", len(urls) + 2)
