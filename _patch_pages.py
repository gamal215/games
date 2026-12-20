import re
src = open('build.py', encoding='utf-8').read()

# 1) استيراد نصوص الصفحات
src = src.replace('from urllib.parse import quote',
                  'from urllib.parse import quote\nfrom i18n_pages import P6', 1)

# 2) مساعد مسار الصفحة بلغتها
helper = '''
def lp(path, lang, base=""):
    """مسار صفحة بلغة معيّنة، بالنسبة لصفحة قاعدة."""
    return base + ("" if lang == "ar" else lang + "/") + path

'''
src = src.replace('def header(lang, base):', helper + 'def header(lang, base):', 1)

# 3) الناف والفوتر بلغة الصفحة
src = src.replace(
 '''    nav = (f'<a class="hide-s" href="{base}wall.html">{WALLT.get(lang, WALLT["en"])}</a>'
           f'<a class="hide-s" href="{base}dev.html">{"حساب المطور" if lang == "ar" else "Developer"}</a>'
           f'<a class="hide-s" href="{base}terms.html">{t["nav"][0]}</a>'
           f'<a class="hide-s" href="{base}submit.html">{t["nav"][1]}</a>'
           f'<a class="hide-s" href="{base}about.html">{t["nav"][2]}</a>')''',
 '''    nav = (f'<a class="hide-s" href="{lp("wall.html", lang, base)}">{WALLT.get(lang, WALLT["en"])}</a>'
           f'<a class="hide-s" href="{lp("dev.html", lang, base)}">{DEVLBL.get(lang, DEVLBL["en"])}</a>'
           f'<a class="hide-s" href="{lp("terms.html", lang, base)}">{t["nav"][0]}</a>'
           f'<a class="hide-s" href="{lp("submit.html", lang, base)}">{t["nav"][1]}</a>'
           f'<a class="hide-s" href="{lp("about.html", lang, base)}">{t["nav"][2]}</a>')''', 1)

src = src.replace(
 '''    links = (f'<a href="{base}wall.html">{WALLT.get(lang, WALLT["en"])}</a>'
             f'<a href="{base}dev.html">{"حساب المطور" if lang == "ar" else "Developer"}</a>'
             f'<a href="{base}terms.html">{t["nav"][0]}</a><a href="{base}submit.html">{t["nav"][1]}</a>'
             f'<a href="{base}about.html">{t["nav"][2]}</a>'
             f'<a href="{base}log.html">{"السجل" if lang == "ar" else "Log"}</a>')''',
 '''    links = (f'<a href="{lp("wall.html", lang, base)}">{WALLT.get(lang, WALLT["en"])}</a>'
             f'<a href="{lp("dev.html", lang, base)}">{DEVLBL.get(lang, DEVLBL["en"])}</a>'
             f'<a href="{lp("terms.html", lang, base)}">{t["nav"][0]}</a><a href="{lp("submit.html", lang, base)}">{t["nav"][1]}</a>'
             f'<a href="{lp("about.html", lang, base)}">{t["nav"][2]}</a>'
             f'<a href="{lp("log.html", lang, base)}">{LOGLBL.get(lang, LOGLBL["en"])}</a>')''', 1)

# 4) رجوع صفحة اللعبة للرئيسية بلغتها
src = src.replace('<a class="back" href="{base}index.html">{t["back"]}</a>',
                  '<a class="back" href="{lp("index.html", lang, base)}">{t["back"]}</a>', 1)

# 5) صفوف حائط الشرف تودّي على صفحة اللعبة بلغتها
src = src.replace('''f'<td><a href="{base}g/{g["slug"]}.html">{esc(d["name"])}</a></td>'
                f'<td class="sc none">—</td>'
                f'<td><a class="chal" href="{esc(g["apk"])}" rel="noopener">{"حمّل APK" if lang == "ar" else "Get the APK"}</a></td></tr>')''',
 '''f'<td><a href="{base}{gurl(g, lang)}">{esc(d["name"])}</a></td>'
                f'<td class="sc none">—</td>'
                f'<td><a class="chal" href="{esc(g["apk"])}" rel="noopener">{APKLBL.get(lang, APKLBL["en"])}</a></td></tr>')''', 1)
src = src.replace('''f'<td><a href="{base}g/{g["slug"]}.html">{esc(d["name"])}</a></td>'
            f'<td class="sc none">—</td>'
            f'<td><a class="chal" href="{esc(g["url"])}" hidden>{esc(wt[4])}</a></td></tr>')''',
 '''f'<td><a href="{base}{gurl(g, lang)}">{esc(d["name"])}</a></td>'
            f'<td class="sc none">—</td>'
            f'<td><a class="chal" href="{esc(g["url"])}" hidden>{esc(wt[4])}</a></td></tr>')''', 1)

# 6) أسماء الناف بلغاتها
labels = '''
DEVLBL = {"ar": "حساب المطور", "en": "Developer", "zh": "开发者", "ru": "Разработчик", "ja": "開発者"}
LOGLBL = {"ar": "السجل", "en": "Log", "zh": "日志", "ru": "Журнал", "ja": "ログ"}
APKLBL = {"ar": "حمّل APK", "en": "Get the APK", "zh": "下载 APK", "ru": "Скачать APK", "ja": "APK をダウンロード"}

'''
src = src.replace('WALLT = {', labels + 'WALLT = {', 1)

# 7) إعادة تسمية الدوال القديمة (عربي/إنجليزي) وإضافة نسخ الخمس لغات
for fn in ('terms', 'submit', 'about', 'wallpage', 'logpage', 'devpage'):
    src = src.replace('def %s(lang):' % fn, 'def _%s2(lang):' % fn, 1)

new = '''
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
  <p class="note">{t["note_acc"]} <a href="{lp("dev.html", lang)}">{t["note_acc_link"]}</a> {t["note_acc2"]}</p>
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
    p3 = t["about_p3"].format(terms=f'<a href="{lp("terms.html", lang)}">{t["terms_link"]}</a>')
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
        return _wall2(lang)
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
        return _log2(lang)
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
        return _dev2(lang)
    t = P6[lang]["dev"]
    base = "../"
    soon = "即将推出" if lang == "zh" else ("Скоро" if lang == "ru" else "近日公開")
    body = f\'\'\'<main class="wrap prose" id="dev">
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
    <button type="button" class="btn s" disabled data-buy="feature">{esc(t["feat"])} · <span id="p-feat">60</span> — {soon}</button>
  </div>
  <p class="rate-msg" id="d-spendmsg" hidden></p>
  <h2>{esc(t["ledger"])}</h2>
  <ul class="ledger" id="d-ledger"></ul>
  <p class="note">{esc(t["points_note"])}</p>
</div>
</main>\'\'\'
    return (head(lang, t["title"], t["kick"], base, URL + lp("dev.html", lang), alts=_alts("dev.html", lang))
            + header(lang, base) + body + footer(lang, base))

'''
src = src.replace('def adminpage(lang):', new + 'def adminpage(lang):', 1)

# 8) بناء الصفحات لكل لغة + sitemap
src = src.replace('''write("terms.html", terms("ar"))
write("en/terms.html", terms("en"))
write("submit.html", submit("ar"))
write("en/submit.html", submit("en"))
write("admin.html", adminpage("ar"))
write("en/admin.html", adminpage("en"))
write("dev.html", devpage("ar"))
write("en/dev.html", devpage("en"))
write("wall.html", wallpage("ar"))
write("en/wall.html", wallpage("en"))
write("log.html", logpage("ar"))
write("en/log.html", logpage("en"))
write("about.html", about("ar"))
write("en/about.html", about("en"))''',
'''for _l in LANGS:
    write(lp("terms.html", _l), terms(_l))
    write(lp("submit.html", _l), submit(_l))
    write(lp("dev.html", _l), devpage(_l))
    write(lp("wall.html", _l), wallpage(_l))
    write(lp("log.html", _l), logpage(_l))
    write(lp("about.html", _l), about(_l))
write("admin.html", adminpage("ar"))
write("en/admin.html", adminpage("en"))''', 1)

src = src.replace('''urls = list(urls) + ["zh/index.html", "ru/index.html", "ja/index.html", "log.html", "en/log.html", "wall.html", "en/wall.html", "dev.html", "en/dev.html"]''',
'''urls = list(urls) + [lp(p, _l) for _l in LANGS for p in ("terms.html", "submit.html", "about.html", "wall.html", "dev.html", "log.html")]
urls += ["zh/index.html", "ru/index.html", "ja/index.html"]''', 1)

open('build.py', 'w', encoding='utf-8').write(src)
print('patched build.py', len(src))
