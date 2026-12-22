"""Checks the built site before publishing: links, images, titles, wording, addresses used in ads.
Run: python3 _build/check.py   (exit code 1 when something is wrong)
"""

import glob
import json
import os
import re
import sys
from html import unescape
from urllib.parse import urldefrag, urljoin

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://atr-ca.com"
ADS = [  # every address that Google Ads uses
    "about-us", "blank", "category/all-products", "category/artisanal", "category/active-qx",
    "product-page/kinetik-tow-rope-36-000-lbs", "product-page/tree-saver-rope-36-000-lbs",
    "product-page/recovery-tow-rope-36-000-lbs",
]
BANNED = re.compile(r"stronger than steel|safer than steel|metal[- ]free|unbreakable gear|dyneema|without metal|shouldn.t fail|prevent failure|"
                    r"30,000 lb|waterproof|lorem|TODO|undefined|None</", re.I)


def served(url):
    """File that GitHub Pages returns for a site path, or None (404)."""
    path = url[len(SITE):].split("?")[0].lstrip("/")
    for c in ([path + "index.html"] if path == "" or path.endswith("/") else [path, path + ".html", path + "/index.html"]):
        if os.path.isfile(os.path.join(ROOT, c)):
            return c
    return None


def main():
    bad = []
    html = {os.path.relpath(f, ROOT): open(f, encoding="utf-8").read() for f in glob.glob(ROOT + "/**/*.html", recursive=True)}
    titles, links = {}, 0
    for f, t in sorted(html.items()):
        url = f"{SITE}/" + re.sub(r"(^|/)index\.html$", r"\1", f)
        canon = re.search(r'<link rel="canonical" href="([^"]+)"', t)
        if 'http-equiv="refresh"' in t or ("noindex" in t and f != "404.html"):
            bad.append((f, "redirect stub or noindex"))
        if f != "404.html":
            if not canon or not served(canon[1]):
                bad.append((f, "canonical points nowhere"))
            elif canon[1] == url:
                title, desc = re.search(r"<title>(.*?)</title>", t)[1], re.search(r'name="description" content="([^"]*)"', t)[1]
                if title in titles:
                    bad.append((f, "same title as " + titles[title]))
                titles[title] = f
                if not 50 <= len(unescape(desc)) <= 230:
                    bad.append((f, f"description length {len(unescape(desc))}"))
        if len(re.findall(r"<h1[ >]", t)) != 1:
            bad.append((f, "needs exactly one h1"))
        body = re.sub(r"(?s)<script.*?</script>", " ", t)
        text = unescape(re.sub(r"<[^>]+>", " ", body))
        for m in BANNED.finditer(text):
            bad.append((f, "wording: " + text[max(0, m.start() - 30):m.end() + 30].strip()))
        if f != "404.html" and len(text.split()) < 150:
            bad.append((f, f"thin page: {len(text.split())} words"))
        for block in re.findall(r'(?s)<script type="application/ld\+json">(.*?)</script>', t):
            json.loads(block)
        for img in re.findall(r"<img\b[^>]*>", t):
            if " alt=" not in img:
                bad.append((f, "img without alt"))
        refs = re.findall(r'\b(?:href|src|data-src)="([^"]*)"', t)
        for group in re.findall(r'\bsrcset="([^"]*)"', t):
            refs += [x.split()[0] for x in group.split(",")]
        for ref in refs:
            ref = unescape(ref)
            if re.match(r"(mailto|tel|data):", ref):
                continue
            full, frag = urldefrag(urljoin(url, ref))
            if not full.startswith(SITE):
                continue
            links += 1
            target = served(full)
            if not target:
                bad.append((f, "broken link " + ref))
            elif frag and target in html and f'id="{frag}"' not in html[target]:
                bad.append((f, "no anchor #" + frag))
    for a in ADS:
        for form in (f"{SITE}/{a}", f"{SITE}/{a}/"):
            if not served(form):
                bad.append((a, "ad address gives 404"))
    for loc in re.findall(r"<loc>(.*?)</loc>", open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()):
        if not served(loc):
            bad.append(("sitemap.xml", "missing " + loc))
    print(f"{len(html)} pages, {links} links, {len(bad)} problems")
    for b in bad:
        print(" -", *b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
