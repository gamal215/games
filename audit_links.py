# -*- coding: utf-8 -*-
"""فاحص لينكات المتجر. بيفشل بصوت عالي لو لقى لينك مكسور أو لينك بيروح لصفحة بلغة تانية."""
import os, re, sys, html

B = os.path.dirname(os.path.abspath(__file__))
LANGS = ("ar", "en", "zh", "ru", "ja")
HREF = re.compile(r'<a\b[^>]*>', re.I)
ATTR = re.compile(r'(\w[\w-]*)="([^"]*)"')

def page_lang(rel):
    parts = rel.split(os.sep)
    if parts[0] in LANGS[1:]:
        return parts[0]
    return "ar"

def pages():
    out = []
    for root, _, files in os.walk(B):
        if any(seg in root for seg in (".git", "__pycache__")):
            continue
        for f in files:
            if f.endswith(".html"):
                out.append(os.path.relpath(os.path.join(root, f), B))
    return sorted(out)

def target_exists(rel_target):
    p = os.path.join(B, rel_target)
    if os.path.isfile(p):
        return True
    if os.path.isdir(p) and os.path.isfile(os.path.join(p, "index.html")):
        return True
    return False

def main():
    bad_missing, bad_lang, checked = [], [], 0
    for rel in pages():
        lang = page_lang(rel)
        base = os.path.dirname(rel)
        src = open(os.path.join(B, rel), encoding="utf-8").read()
        for tag in HREF.findall(src):
            attrs = dict(ATTR.findall(tag))
            href = html.unescape(attrs.get("href", ""))
            if not href or href.startswith(("http://", "https://", "mailto:", "tel:", "#", "javascript:")):
                continue
            if "hreflang" in attrs:      # مبدّل اللغة — بيروح لغة تانية بالقصد
                continue
            clean = href.split("#")[0].split("?")[0]
            if not clean:
                continue
            resolved = os.path.normpath(os.path.join(base, clean))
            checked += 1
            if not target_exists(resolved):
                bad_missing.append((rel, href, resolved))
                continue
            if resolved.endswith(".html"):
                tlang = page_lang(resolved)
                if tlang != lang:
                    bad_lang.append((rel, href, tlang))

    if bad_missing or bad_lang:
        print("FAIL — audit failed", file=sys.stderr)
        for rel, href, resolved in bad_missing:
            print(f"  MISSING  {rel} -> {href}  ({resolved} غير موجود)", file=sys.stderr)
        for rel, href, tlang in bad_lang:
            print(f"  LANGUAGE {rel} ({page_lang(rel)}) -> {href}  بيودّي على صفحة {tlang}", file=sys.stderr)
        print(f"  {len(bad_missing)} لينك مكسور، {len(bad_lang)} لينك بلغة غلط", file=sys.stderr)
        return 1
    print(f"OK — {len(pages())} صفحة، {checked} لينك داخلي، 0 مكسور، 0 بلغة غلط")
    return 0

if __name__ == "__main__":
    sys.exit(main())
