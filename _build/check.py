"""Checks the built site before publishing: links, images, titles, wording, addresses used in ads.
Run: python3 _build/check.py   (exit code 1 when something is wrong)
"""

import glob
import json
import os
import re
import struct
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


def check_ld(d, page_text):
    """Problems that Google Search Console reports for our structured data."""
    kind, out = d.get("@type"), []
    if kind == "Product":
        for k in ("name", "description", "image", "sku", "brand", "gtin12", "offers"):
            if not d.get(k):
                out.append("Product without " + k)
        if re.search(r"\s|[^\x21-\x7e]", d.get("sku", "")):
            out.append("sku with spaces or special characters")
        g = d.get("gtin12", "")
        if not re.fullmatch(r"\d{12}", g) or sum(int(c) * (3 if i % 2 == 0 else 1) for i, c in enumerate(g)) % 10:
            out.append("wrong UPC " + g)
        if d.get("aggregateRating") or d.get("review"):
            out.append("Amazon ratings are not allowed in structured data")
        o = d.get("offers") or {}
        if o.get("@type") != "AggregateOffer" or not float(o.get("lowPrice") or 0) > 0 or o.get("priceCurrency") != "USD":
            out.append("offers without a valid price")
        elif f"${o['lowPrice']}" not in page_text:
            out.append(f"price {o['lowPrice']} is not shown on the page")
    if kind == "BreadcrumbList" and not all(x.get("name") and served(x.get("item", "")) for x in d["itemListElement"]):
        out.append("breadcrumb without name or with a broken link")
    if kind == "Article" and not all(re.search(r"T.*[+-]\d\d:\d\d$", d.get(k, "")) for k in ("datePublished", "dateModified")):
        out.append("article date without time zone")
    return out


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
        types = []
        for block in re.findall(r'(?s)<script type="application/ld\+json">(.*?)</script>', t):
            data = json.loads(block)
            types.append(data.get("@type"))
            bad += [(f, x) for x in check_ld(data, text)]
        if canon and "/products/" in canon[1] and types.count("Product") != 1:
            bad.append((f, "product page needs exactly one Product block"))
        levels = [int(x) for x in re.findall(r"<h([1-6])[ >]", t)]
        if any(b - a > 1 for a, b in zip(levels, levels[1:])):
            bad.append((f, "skipped heading level"))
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
    with open(os.path.join(ROOT, "img/brand/favicon.png"), "rb") as f:
        size = struct.unpack(">II", f.read(24)[16:])
    if size[0] != size[1] or size[0] < 48:
        bad.append(("favicon.png", f"must be square and at least 48 px, got {size}"))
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
