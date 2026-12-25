"""Builds the static site atr-ca.com into the repo root.
Run: ATR_CUSTOM_DOMAIN=1 python3 _build/build.py && python3 _build/check.py
ATR_CUSTOM_DOMAIN=1 keeps the CNAME file: without it the domain atr-ca.com is disconnected.
"""

import hashlib
import html
import json
import re
import os
import sys
import zlib
from datetime import date

sys.path.insert(0, os.path.dirname(__file__))
from products import PRODUCTS, ORIGIN, amazon_url, MAIN_ASIN, COMPARE, COMPARE_ROWS, GTIN, RATINGS, RATINGS_DATE, QA, WITH_RING  # noqa: E402
import aplus_text  # noqa: E402
import csv  # noqa: E402
import glob  # noqa: E402

STORE_URL = "https://www.amazon.com/stores/ATR/page/E23582D6-B549-4316-9959-66BAC4BFBD02"  # our Amazon Store

# ---- Prices: latest SP-API price snapshot from the private Amazon project ----
PRICE_GLOB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "Amazon", "data", "raw", "*", "listing-prices_*.csv")
PRICES, PRICE_DATE = {}, None
_files = sorted(glob.glob(PRICE_GLOB))
if _files:
    PRICE_DATE = os.path.basename(_files[-1])[len("listing-prices_"):-4]
    with open(_files[-1], encoding="utf-8") as _f:
        for _row in csv.DictReader(line for line in _f if not line.startswith("#")):
            try:
                PRICES[_row["asin"]] = float(_row["listing_price"])
            except (KeyError, ValueError):
                pass


def price_date_text():
    if not PRICE_DATE:
        return ""
    d = date.fromisoformat(PRICE_DATE)
    return d.strftime("%b %-d, %Y")


def ratings_date_text():
    return date.fromisoformat(RATINGS_DATE).strftime("%b %-d, %Y")


RATING_NOTE = f"Star ratings as shown on Amazon on {ratings_date_text()}. Variations of one product share their ratings."


def stars_html(asin, link=False, compact=False):
    if asin not in RATINGS:
        return ""
    r, n = RATINGS[asin]
    pct = round(r / 5 * 100)
    label = f"{r} out of 5 stars, {n} ratings on Amazon"
    inner = (f'<span class="stars" style="--pct:{pct}%" aria-hidden="true">★★★★★</span>'
             f'<span class="rating-num">{r}</span><span class="rating-count">({n}{"" if compact else " ratings on Amazon"})</span>')
    if link:
        return (f'<a class="rating" href="{e(amazon_url(asin))}#customerReviews" target="_blank" rel="noopener sponsored" '
                f'aria-label="{e(label)} — read reviews on Amazon">{inner}</a>')
    return f'<div class="rating" role="img" aria-label="{e(label)}">{inner}</div>'


def price_html(asin, size=""):
    if asin not in PRICES:
        return ""
    return (f'<div class="price {size}"><strong>${PRICES[asin]:.2f}</strong>'
            f'<span>on Amazon · {e(price_date_text())}</span></div>')


# ---- A+ content (from Amazon A+, see _build/aplus_extract.py) ----
APLUS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aplus.json")
APLUS = json.load(open(APLUS_PATH, encoding="utf-8")) if os.path.exists(APLUS_PATH) else {}
APLUS = aplus_text.clean(APLUS)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://atr-ca.com"


def published_email():
    """Address the owner already put on the site, so a rebuild without the variable does not drop it."""
    try:
        with open(os.path.join(ROOT, "contact", "index.html"), encoding="utf-8") as f:
            m = re.search(r'href="mailto:([^"?]+)"', f.read())
        return html.unescape(m[1]) if m else ""
    except FileNotFoundError:
        return ""


# The owner sets ATR_CONTACT_EMAIL to change the address; ATR_CONTACT_EMAIL= (empty) removes it from the site.
EMAIL = os.environ.get("ATR_CONTACT_EMAIL", published_email()).strip()
PHONE = os.environ.get("ATR_CONTACT_PHONE", "").strip()
ADDRESS = os.environ.get("ATR_CONTACT_ADDRESS", "").strip() or "Irvine, California, USA"
TODAY = date.today().isoformat()
POLICY_DATE = "December 21, 2026"  # change by hand when the text of a policy changes
GUIDE_DATE = "2026-12-22"  # change by hand when the text of the guide changes; shown on the page
e = html.escape


def asset(path):
    """Address with a content mark, so browsers do not keep an old script or style."""
    with open(os.path.join(ROOT, path.lstrip("/")), "rb") as f:
        return f"{path}?v={zlib.crc32(f.read()):08x}"


AMZ_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7M9 7h8v8"/></svg>'


def mail_link(cls="accent"):
    return f'<a class="{cls}" href="mailto:{e(EMAIL)}">{e(EMAIL)}</a>' if EMAIL else ""


def amz_btn(asin, label="Buy on Amazon", cls="btn btn-amazon", extra=""):
    return (
        f'<a class="{cls}" href="{e(amazon_url(asin))}" target="_blank" rel="noopener sponsored" '
        f"{extra}>{label} {AMZ_ICON}</a>"
    )


def head(
    title, desc, path, og_img="/img/brand/hero.jpg", jsonld=None, og_type="website"
):
    ld = ""
    for block in jsonld or []:
        ld += f'<script type="application/ld+json">{json.dumps(block, ensure_ascii=False)}</script>\n'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="ATR Off-Road Recovery Gear">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}{og_img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0f1113">
<meta name="msvalidate.01" content="FBFB2C76E964F2FAFBCBC0F5C20F2E34">
<link rel="icon" type="image/png" sizes="192x192" href="/img/brand/favicon.png">
<link rel="apple-touch-icon" href="/img/brand/apple-touch-icon.png">
<link rel="stylesheet" href="{asset("/assets/site.css")}">
{ld}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""


def header(active=""):
    def nav(href, label, key):
        cur = ' aria-current="page"' if key == active else ""
        return f'<a href="{href}"{cur}>{label}</a>'

    return f"""<header class="site-header">
  <div class="wrap">
    <a class="brand" href="/" aria-label="ATR home"><img src="{asset("/img/brand/logo-sm.png")}" alt="ATR" width="128" height="44"></a>
    <button class="menu-toggle" aria-expanded="false" aria-controls="nav">Menu</button>
    <nav class="nav" id="nav" aria-label="Main">
      {nav("/shop/", "Shop", "shop")}
      {nav("/products/off-road-recovery-kit/", "Recovery Kit", "kit")}
      {nav("/guides/off-road-recovery-kit-checklist/", "Guide", "guide")}
      {nav("/about/", "About", "about")}
      <a class="btn btn-amazon btn-sm" href="{e(STORE_URL)}" target="_blank" rel="noopener sponsored">ATR on Amazon {AMZ_ICON}</a>
    </nav>
  </div>
</header>
<main id="main">
"""


def footer():
    contact = (
        f"<li>{mail_link('')}</li>"
        if EMAIL
        else "<li>Amazon: “Contact seller” on your order</li>"
    )
    contact += '<li><a href="/contact/">Contact page</a></li>'
    return f"""</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <img src="{asset("/img/brand/logo-sm.png")}" alt="ATR" width="128" height="44">
        <p>Off-road recovery gear with honest ratings. Born in California, est. 2019.</p>
      </div>
      <div>
        <h2>Shop</h2>
        <ul>
          <li><a href="/products/soft-shackles-3-4-in-2-pack/">Soft shackles</a></li>
          <li><a href="/products/off-road-recovery-kit/">Recovery kit</a></li>
          <li><a href="/products/recovery-ring/">Recovery ring</a></li>
          <li><a href="/products/tree-saver-strap/">Tree saver</a></li>
          <li><a href="/products/recovery-tow-strap-20-ft/">Tow strap</a></li>
        </ul>
      </div>
      <div>
        <h2>Learn</h2>
        <ul>
          <li><a href="/guides/off-road-recovery-kit-checklist/">Recovery kit checklist</a></li>
          <li><a href="/#faq">FAQ</a></li>
          <li><a href="/about/">About ATR</a></li>
          <li><a href="/gallery/">Gallery</a></li>
          <li><a href="/shipping-returns/">Shipping &amp; returns</a></li>
        </ul>
      </div>
      <div>
        <h2>Contact</h2>
        <ul>
          {contact}
          <li>Prosperuss LLC<br>{e(ADDRESS)}</li>
        </ul>
      </div>
    </div>
    <div class="legal">
      <span>© {date.today().year} Prosperuss LLC. ATR is a brand of Prosperuss LLC.</span>
      <span><a href="/terms/">Terms</a> · <a href="/privacy/">Privacy</a> · <a href="/accessibility/">Accessibility</a> · Amazon and the Amazon logo are trademarks of Amazon.com, Inc. or its affiliates.</span>
    </div>
  </div>
</footer>
<script src="{asset("/assets/site.js")}" defer></script>
</body>
</html>
"""


def org_ld():
    d = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "ATR",
        "legalName": "Prosperuss LLC",
        "url": SITE,
        "logo": f"{SITE}/img/brand/logo.png",
        "foundingDate": "2019",
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Irvine",
            "addressRegion": "CA",
            "addressCountry": "US",
        },
    }
    if EMAIL:
        d["email"] = EMAIL
    return d


def card(p):
    hot = " hot" if p.get("featured") else ""
    chips = "".join(f"<li>{e(c)}</li>" for c in p["chips"])
    return f"""<article class="card" data-cat="{e(p["category"])}">
  <a class="card-media" href="/products/{p["slug"]}/" tabindex="-1" aria-hidden="true">
    <span class="tag{hot}">{e(p["category"])}</span>
    <img src="/img/p/{p["img"]}-1-s.jpg" alt="" width="480" height="480" loading="lazy">
  </a>
  <div class="card-body">
    <h3><a href="/products/{p["slug"]}/">ATR {e(p["name"])}</a></h3>
    {stars_html(p["asin"], compact=True)}
    <p>{e(p["short"])}</p>
    <ul class="chips">{chips}</ul>
    {price_html(p["asin"])}
    <div class="card-actions">
      {amz_btn(p["asin"], "Buy on Amazon", "btn btn-amazon btn-sm")}
      <a class="btn btn-ghost btn-sm" href="/products/{p["slug"]}/">Details</a>
    </div>
  </div>
</article>"""


def compare_html(highlight=None, title="Compare ATR gear", eyebrow="Side by side"):
    cols = [p for p in PRODUCTS if p["asin"] in COMPARE]

    def td(p, inner):
        cls = ' class="hl"' if p["asin"] == highlight else ""
        return f"<td{cls}>{inner}</td>"

    head_cells = ""
    for p in cols:
        cls = ' class="hl"' if p["asin"] == highlight else ""
        head_cells += (f'<th scope="col"{cls}><a href="/products/{p["slug"]}/">'
                       f'<img src="/img/p/{p["img"]}-1-s.jpg" alt="" width="120" height="120" loading="lazy">'
                       f'<span>ATR {e(p["name"])}</span></a></th>')
    rows = ""
    if PRICES:
        rows += '<tr><th scope="row">Price on Amazon</th>'
        for p in cols:
            rows += td(p, f"<strong>${PRICES[p['asin']]:.2f}</strong>" if p["asin"] in PRICES else "—")
        rows += "</tr>"
    rows += '<tr><th scope="row">Amazon rating</th>' + "".join(
        td(p, f"★ {RATINGS[p['asin']][0]} ({RATINGS[p['asin']][1]})" if p["asin"] in RATINGS else "—") for p in cols) + "</tr>"
    for i, name in enumerate(COMPARE_ROWS):
        rows += f'<tr><th scope="row">{e(name)}</th>' + "".join(td(p, e(COMPARE[p["asin"]][i])) for p in cols) + "</tr>"
    rows += '<tr><th scope="row">Works with recovery ring</th>' + "".join(td(p, WITH_RING.get(p["asin"], "✓")) for p in cols) + "</tr>"
    rows += '<tr><th scope="row"></th>' + "".join(td(p, amz_btn(p["asin"], "Buy", "btn btn-amazon btn-sm")) for p in cols) + "</tr>"
    note = f'<p class="muted small">{e(RATING_NOTE)}</p>'
    if PRICES:
        note = f'<p class="muted small">Prices as shown on Amazon on {e(price_date_text())}; check Amazon for the current price. {e(RATING_NOTE)}</p>'
    return f"""<section class="band" aria-labelledby="cmp-title">
  <div class="wrap">
    <div class="section-head"><div><span class="eyebrow">{e(eyebrow)}</span><h2 id="cmp-title">{e(title)}</h2></div>
    <p class="muted">Breaking strength, size and best use for every ATR product.</p></div>
    <p class="table-hint">Swipe the table sideways to see all products →</p>
    <div class="table-scroll" tabindex="0" role="region" aria-labelledby="cmp-title"><table class="compare compare-wide"><thead><tr><th scope="col"></th>{head_cells}</tr></thead><tbody>{rows}</tbody></table></div>
    {note}
  </div>
</section>"""


def _img(i, cls=""):
    if not i:
        return ""
    c = f' class="{cls}"' if cls else ""
    return f'<img src="{i["src"]}" alt="{e(i["alt"])}" width="{i["w"]}" height="{i["h"]}" loading="lazy"{c}>'


def aplus_html(p):
    parts = []
    for m in APLUS.get(p["img"], []):
        t = m["type"]
        if t == "banner" and m.get("desktop"):
            text = ""
            if m.get("headline") or m.get("text"):
                text = (f'<div class="ap-banner-text"><span class="eyebrow">{e(m.get("sub", ""))}</span>'
                        f'<h2>{e(m.get("headline", ""))}</h2><p>{e(m.get("text", ""))}</p></div>')
            mob = m.get("mobile")
            source = f'<source media="(max-width: 700px)" srcset="{mob["src"]}">' if mob else ""
            pic = f"<picture>{source}{_img(m['desktop'])}</picture>"
            cls = "ap-banner has-text" if text else "ap-banner"
            parts.append(f'<section class="{cls}">{pic}{text}</section>')
        elif t == "features":
            items = "".join(
                f'<div class="ap-card">{_img(it.get("img"))}<h3>{e(it["title"])}</h3><p>{e(it["text"])}</p></div>'
                for it in m["items"])
            parts.append(f'<section class="ap-section"><div class="wrap">{_img(m.get("image"), "ap-wide")}'
                         f'<div class="ap-grid">{items}</div></div></section>')
        elif t == "columns":
            items = "".join(
                f'<div class="ap-card"><span class="ap-step">{n}</span>{_img(it.get("img"))}'
                f'<h3>{e(it["title"])}</h3><p>{e(it["text"])}</p></div>'
                for n, it in enumerate(m["items"], 1))
            hint = '<p class="muted">Photos show the 1/2 in shackle; the steps are the same.</p>' if p["img"] in ("shackle34", "shackle1") else ""
            parts.append(f'<section class="ap-section"><div class="wrap"><h2>{e(m["headline"])}</h2>{hint}'
                         f'<div class="ap-grid ap-grid-{len(m["items"])}">{items}</div></div></section>')
    return "\n".join(parts)


def relativize(path, content):
    """Turn root links (/x) into relative ones (../x) so the site works both on
    atr-ca.com and on the temporary GitHub address (…github.io/atr-site/)."""
    if not path.endswith(".html") or path == "404.html":
        return content
    depth = path.strip("/").count("/")
    prefix = "../" * depth

    def fix(m):
        rel = prefix + m.group(2)
        if not rel or rel.startswith("#"):  # home page itself, also from /about-us.html
            rel = "./" + rel
        return f'{m.group(1)}="{rel}'

    return re.sub(r'\b(href|src|data-src)="/(?!/)([^"]*)', fix, content)


def one_address_per_photo(node, seen):
    """Amazon gives every product its own copy of shared photos; link all products to one copy."""
    if isinstance(node, dict):
        if "src" in node:
            file = os.path.join(ROOT, node["src"].lstrip("/"))
            if os.path.exists(file):  # a few Amazon photos were not downloaded and are not used
                with open(file, "rb") as f:
                    node["src"] = seen.setdefault(hashlib.md5(f.read()).hexdigest(), node["src"])
        node = list(node.values())
    if isinstance(node, list):
        for x in node:
            one_address_per_photo(x, seen)


one_address_per_photo(APLUS, {})

RAW = {}  # path -> HTML before links are made relative; reused for the old Wix addresses


def light_photos(content):
    """Use the .webp copy of a photo when there is one. og:image stays .jpg: some networks do not show webp."""
    def fix(m):
        return m[1] + ".webp" if os.path.exists(os.path.join(ROOT, m[1].lstrip("/") + ".webp")) else m[0]

    return "\n".join(
        line if 'property="og:image"' in line else re.sub(r"(/img/(?:p|brand|aplus/\w+)/[\w-]+)\.jpg", fix, line)
        for line in content.split("\n"))


def write(path, content):
    if path.endswith(".html"):
        content = light_photos(content)
    RAW[path.lstrip("/")] = content
    content = relativize(path.lstrip("/"), content)
    full = os.path.join(ROOT, path.lstrip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


def build_home():
    kit = next(p for p in PRODUCTS if p["slug"] == "off-road-recovery-kit")
    cats = []
    for p in PRODUCTS:
        if p["category"] not in cats:
            cats.append(p["category"])
    filters = (
        '<button type="button" aria-pressed="true" data-filter="all">All</button>'
        + "".join(
            f'<button type="button" aria-pressed="false" data-filter="{e(c)}">{e(c)}</button>'
            for c in cats
        )
    )
    contact_answer = (
        "For orders placed on Amazon, contact us through your Amazon order page (Contact seller). "
        + (
            f"For anything else, email {EMAIL} — a real person in California answers."
            if EMAIL
            else "A real person in California answers."
        )
    )
    faq = [
        (
            "Where can I buy ATR gear?",
            "All ATR products are sold on Amazon.com and shipped by Amazon. Every “Buy on Amazon” button on this site opens the product page on Amazon, where you see the current price, delivery date and customer reviews.",
        ),
        (
            "What does “breaking strength” mean?",
            "Breaking strength (BS) is the most a new item is rated to hold before it fails. It is not the load you should work at. For everyday use, stay under the working load limit (WLL) on the product page — for example, our recovery ring is rated BS 66,000 lb and WLL 33,000 lb.",
        ),
        (
            "Can I use the recovery ring with steel winch cable?",
            "No. The ATR recovery ring is made for synthetic winch rope only. Steel cable can damage the groove and the ring is not rated for that use.",
        ),
        (
            "Why soft shackles instead of steel D-rings?",
            "Soft shackles are much lighter, do not rust, and carry less mass that can fly if something fails. They also do not scratch paint or rattle. Steel still has its place — soft shackles need smooth, rated attachment points and should be kept away from sharp edges.",
        ),
        (
            "How do I check a soft shackle before use?",
            "Look along the whole rope and sleeve: no cuts, no glazed or melted fibers, no heavy fuzzing, and a knot that sits tight. If you find damage, replace the shackle — do not repair it.",
        ),
        ("I have a question about an order or product.", contact_answer),
    ]
    faq_html = "".join(
        f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faq
    )
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faq
        ],
    }
    web_ld = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": "ATR Off-Road Recovery Gear",
        "alternateName": ["ATR", "atr-ca.com"],
        "url": SITE + "/",
    }

    out = head(
        "ATR Off-Road Recovery Gear — Soft Shackles, Straps & Rings",
        "ATR makes off-road recovery gear with honest ratings: UHMWPE soft shackles up to 66,200 lb, tree saver and tow straps, aluminum recovery ring and a complete recovery kit. Inspected in California, sold on Amazon.",
        "/",
        jsonld=[org_ld(), web_ld, faq_ld],
    )
    out += header()
    out += f"""
<section class="hero" aria-labelledby="hero-title">
  <div class="hero-bg"><img src="/img/brand/hero-l.jpg" srcset="/img/brand/hero-m.jpg 1000w, /img/brand/hero-l.jpg 1600w" sizes="100vw" alt="Black pickup truck stuck to the axles in desert sand" width="1600" height="1200" fetchpriority="high"></div>
  <div class="wrap">
    <span class="eyebrow">Born in California · Est. 2019</span>
    <h1 id="hero-title">Get unstuck. <span class="accent">Get home.</span></h1>
    <p class="lead">Soft shackles, tree savers, tow straps and recovery rings with breaking strength printed in plain pounds. Inspected in California, field-tested off-road, delivered by Amazon.</p>
    <div class="hero-cta">
      <a class="btn btn-amazon" href="#shop">Shop the gear</a>
      <a class="btn btn-ghost" href="/products/off-road-recovery-kit/">See the complete kit</a>
    </div>
    <div class="badges"><span>Ratings in lb on every item</span><span>UHMWPE — no rust, no steel weight</span><span>Fulfilled by Amazon</span></div>
  </div>
</section>

<section class="band" aria-label="Why ATR" style="padding:48px 0">
  <div class="wrap">
    <div class="values">
      <div><strong>Honest numbers</strong><p>Breaking strength and working load limit in plain pounds. No “unbreakable” claims.</p></div>
      <div><strong>Synthetic first</strong><p>UHMWPE shackles and polyester straps: light, rust-proof and easy on your paint.</p></div>
      <div><strong>Checked in CA</strong><p>Every batch is inspected in California and the gear is used on real trails in the Mojave.</p></div>
      <div><strong>One complete kit</strong><p>Anchor, connections and a ring that work together — no guessing what fits.</p></div>
    </div>
  </div>
</section>

<section id="shop" aria-labelledby="shop-title">
  <div class="wrap">
    <div class="section-head">
      <div><span class="eyebrow">The lineup</span><h2 id="shop-title">Recovery gear</h2></div>
      <div class="filters" role="group" aria-label="Filter products">{filters}</div>
    </div>
    <div class="grid" id="product-grid">
      {"".join(card(p) for p in PRODUCTS)}
    </div>
  </div>
</section>

<section class="band" aria-labelledby="kit-title">
  <div class="wrap feature">
    <div class="feature-media"><img src="/img/p/kit-1.jpg" srcset="/img/p/kit-1-m.jpg 800w, /img/p/kit-1.jpg 1200w" sizes="(max-width: 900px) 88vw, 560px" alt="ATR recovery kit: orange tree saver strap, two black soft shackles and a black aluminum recovery ring" width="1200" height="1185" loading="lazy"></div>
    <div>
      <span class="eyebrow">Best place to start</span>
      <h2 id="kit-title">The complete winch rigging kit</h2>
      <p class="lead">Everything between your winch line and the anchor, in one box. Built to work together, rated in pounds.</p>
      <ol>
        <li><div><strong>Tree saver 3.5 in × 8 ft</strong><span>36,000 lb breaking strength — protects the tree and spreads the load.</span></div></li>
        <li><div><strong>Two soft shackles 1/2 in × 24 in</strong><span>41,200 lb breaking strength each, with abrasion sleeves.</span></div></li>
        <li><div><strong>Aluminum recovery ring</strong><span>66,000 lb breaking strength — redirect synthetic rope or double your pull.</span></div></li>
      </ol>
      <div class="hero-cta">
        {amz_btn(kit["asin"], "Buy the kit on Amazon")}
        <a class="btn btn-ghost" href="/products/off-road-recovery-kit/">Kit details</a>
      </div>
    </div>
  </div>
</section>

{compare_html()}

<section aria-labelledby="compare-title">
  <div class="wrap">
    <div class="section-head">
      <div><span class="eyebrow">Synthetic vs steel</span><h2 id="compare-title">Why soft shackles</h2></div>
      <p class="muted">Steel D-rings still work. Here is why more and more drivers carry synthetic connections instead.</p>
    </div>
    <div class="table-scroll">
    <table class="compare">
      <thead><tr><th scope="col"></th><th scope="col">ATR soft shackle</th><th scope="col">Steel D-ring shackle</th></tr></thead>
      <tbody>
        <tr><th scope="row">Weight</th><td class="good">Light — easy to carry several</td><td>Heavy; adds up in a kit</td></tr>
        <tr><th scope="row">If something fails</th><td class="good">Less flying mass than steel, but a loaded line can still snap back. Stand clear</td><td>Heavy metal can become a projectile</td></tr>
        <tr><th scope="row">Weather</th><td class="good">Does not rust</td><td>Pins can rust and seize</td></tr>
        <tr><th scope="row">Your paint</th><td class="good">Soft, no rattling or chips</td><td>Scratches bumpers and hooks</td></tr>
        <tr><th scope="row">Watch out for</th><td>Sharp edges and rough recovery points — use smooth, rated points</td><td>Side loading and over-tightened pins</td></tr>
      </tbody>
    </table>
    </div>
    <p style="margin-top:22px"><a class="accent" href="/guides/off-road-recovery-kit-checklist/">Read the recovery kit checklist →</a></p>
  </div>
</section>

<section class="story" aria-labelledby="story-title">
  <div class="story-bg"><img src="/img/brand/mountains.jpg" alt="" width="1400" height="955" loading="lazy"></div>
  <div class="wrap grid-2">
    <div>
      <span class="eyebrow">About ATR</span>
      <h2 id="story-title">Built by a driver who got stuck</h2>
      <p class="lead">ATR started in 2019 in California with a simple idea: recovery gear should tell you the truth about its strength and come as a set that works together.</p>
      <p class="muted">We are a small, family-owned company. Every batch is inspected in California, and the gear rides in our own trucks on desert trails.</p>
      <a class="btn btn-ghost" href="/about/">Our story</a>
    </div>
    <div class="facts">
      <div><strong>2019</strong><span>The ATR idea is born in California</span></div>
      <div><strong>66,200 lb</strong><span>Breaking strength of our 3/4 in soft shackle</span></div>
      <div><strong>22,000 lb</strong><span>Its working load limit</span></div>
      <div><strong>Mojave</strong><span>Where the gear gets tested</span></div>
    </div>
  </div>
</section>

<section id="faq" aria-labelledby="faq-title">
  <div class="wrap">
    <span class="eyebrow">Questions</span>
    <h2 id="faq-title">FAQ</h2>
    <div class="faq">{faq_html}</div>
  </div>
</section>

<section class="cta-band" aria-label="Shop on Amazon">
  <div class="wrap">
    <h2>Ready for the next trail?</h2>
    <a class="btn" href="{e(STORE_URL)}" target="_blank" rel="noopener sponsored">Shop ATR on Amazon {AMZ_ICON}</a>
  </div>
</section>
"""
    out += footer()
    write("index.html", out)


def build_product(p):
    path = f"/products/{p['slug']}/"
    imgs = [f"/img/p/{p['img']}-{i}.jpg" for i in p["photos"]]
    thumbs = ""
    for i, src in enumerate(imgs, 1):
        cur = ' aria-current="true"' if i == 1 else ""
        thumbs += (
            f'<button type="button" data-src="{src}" aria-label="Show photo {i}"{cur}>'
            f'<img src="{src.replace(".jpg", "-s.jpg")}" alt="" width="480" height="480" loading="lazy"></button>'
        )
    specs = "".join(
        f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k, v in p["specs"]
    )
    body = "".join(f"<p>{e(t)}</p>" for t in p["body"])
    related = [q for q in PRODUCTS if q["slug"] != p["slug"]][:3]
    title = f"{p.get('title') or p['name']} | ATR"
    desc = f"ATR {p['name']}: {', '.join(p['chips'])}. Buy on Amazon."
    product_ld = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": f"ATR {p['name']}",
        "brand": {"@type": "Brand", "name": "ATR"},
        "description": " ".join(p["body"]),
        "image": [f"{SITE}/img/p/{p['img']}-{i}.jpg" for i in p["clean_photos"]],  # no photos with text on them
        "sku": p["asin"],
        "gtin12": GTIN[p["asin"]],
        "url": SITE + path,
        "category": p["category"],
        "manufacturer": {"@type": "Organization", "name": "Prosperuss LLC"},
    }
    # Google needs a price here; same figure as shown on the page. AggregateOffer, not Offer: with Offer
    # Google may treat us as the shop and ask for our own shipping and return terms, but Amazon handles both.
    price = f"{PRICES[p['asin']]:.2f}"  # no price = stop the build: without it Google rejects the product
    product_ld["offers"] = {
        "@type": "AggregateOffer",
        "lowPrice": price,
        "highPrice": price,
        "priceCurrency": "USD",
        "offerCount": 1,
        "url": SITE + path,
    }
    crumbs_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {
                "@type": "ListItem",
                "position": 2,
                "name": "Shop",
                "item": SITE + "/shop/",
            },
            {
                "@type": "ListItem",
                "position": 3,
                "name": p["name"],
                "item": SITE + path,
            },
        ],
    }
    out = head(
        title,
        desc,
        path,
        og_img=imgs[0],
        jsonld=[product_ld, crumbs_ld],
        og_type="product",
    )
    out += header("kit" if p["slug"] == "off-road-recovery-kit" else "shop")
    out += f"""
<div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/shop/">Shop</a> / {e(p["category"])} / <span aria-current="page">{e(p["name"])}</span></nav>
  <div class="product">
    <div>
      <div class="gallery-main"><img id="main-photo" src="{imgs[0]}" srcset="{imgs[0][:-4]}-m.jpg 800w, {imgs[0]} 1200w" sizes="(max-width: 700px) 92vw, (max-width: 1200px) 48vw, 560px" fetchpriority="high" alt="ATR {e(p["name"])}" width="1200" height="1200"></div>
      <div class="thumbs" role="group" aria-label="Product photos">{thumbs}</div>
    </div>
    <div class="product-info">
      <span class="eyebrow">{e(p["category"])}</span>
      <h1>ATR {e(p["name"])}</h1>
      {stars_html(p["asin"], link=True)}
      <p class="lead">{e(p["short"])}</p>
      <table class="specs"><tbody>{specs}</tbody></table>
      <div class="buy-box">
        {price_html(p["asin"], "big")}
        {amz_btn(p["asin"], "Buy on Amazon")}
        <small>Sold and shipped through Amazon. The price shown was checked on {e(price_date_text())}; the current price, delivery date and reviews are on the Amazon page. {e(RATING_NOTE)}</small>
      </div>
    </div>
  </div>
</div>
{aplus_html(p)}
<div class="wrap">
  <div class="prose" style="padding:40px 0">
    <h2>About this item</h2>
    {body}
    <p class="muted">{e(ORIGIN)}</p>
    <div class="safety"><strong>Safety</strong>{e(p["safety"])}</div>
    <h2>Common questions</h2>
    <div class="faq">{"".join(f"<details open><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in QA[p["asin"]])}</div>
    <p class="muted">Orders, delivery and returns are handled by Amazon. <a class="accent" href="/shipping-returns/">How it works</a></p>
  </div>
</div>
<section class="band" aria-labelledby="more-title">
  <div class="wrap">
    <div class="section-head"><h2 id="more-title">Complete your kit</h2></div>
    <div class="grid">{"".join(card(q) for q in related)}</div>
  </div>
</section>
"""
    out += footer()
    write(path + "index.html", out)


def simple_page(path, title, desc, h1, eyebrow, inner, active="", jsonld=None):
    out = head(title, desc, path, jsonld=jsonld)
    out += header(active)
    out += f"""
<div class="page-hero"><div class="wrap"><span class="eyebrow">{e(eyebrow)}</span><h1>{h1}</h1></div></div>
<div class="wrap prose" style="padding:50px 0 90px">
{inner}
</div>
"""
    out += footer()
    write(path + "index.html", out)


def build_about():
    contact = (
        f"Questions about gear, bulk orders or partnerships: {mail_link()}. "
        if EMAIL
        else ""
    )
    inner = f"""
<p class="lead">ATR is a small, family-owned off-road recovery brand from California. The idea was born in 2019, and the company behind it — Prosperuss LLC — has been registered in California since 2020.</p>
<img src="/img/aplus/brand/m1-d.jpg" alt="ATR off-road accessories — desert trail in California" width="1464" height="625" style="border-radius:16px;margin:10px 0 30px" loading="lazy">
<h2>Why we started</h2>
<p>Anyone who has spent a day digging a truck out of sand knows the feeling: you need gear you can trust, and you need to know what it is actually rated for. Too many recovery products hide behind vague words like “heavy duty”. We print breaking strength in pounds, state the working load limit where it applies, and put safety notes on every product.</p>
<h2>How we make it</h2>
<ul>
  <li><strong>Designed in California.</strong> Sizes and ratings are chosen to work together as one kit: tree saver, soft shackles, recovery ring and tow strap.</li>
  <li><strong>Inspected in California.</strong> Our products are manufactured overseas. Every batch is assembled and checked here before it goes to Amazon.</li>
  <li><strong>Field-tested.</strong> The gear rides in our own trucks and is used on desert trails in the Mojave.</li>
</ul>
<img src="/img/aplus/shackle34/m7-d.jpg" alt="{aplus_text.TEAM_ALT}" width="1464" height="600" style="border-radius:16px;margin:20px 0 30px" loading="lazy">
<h2>Why Amazon</h2>
<p>We sell through Amazon so you get fast delivery, easy returns and real customer reviews in one place. Every “Buy on Amazon” button on this site takes you straight to the product.</p>
<h2>Contact</h2>
<p>{contact}For an Amazon order, the fastest way is the “Contact seller” link on your Amazon order page.</p>
"""
    simple_page(
        "/about/",
        "About ATR — Off-Road Recovery Gear from California",
        "ATR is a small, family-owned California off-road recovery brand, est. 2019: honest breaking-strength ratings, gear inspected in California and field-tested in the Mojave.",
        "Honest gear for getting unstuck",
        "About ATR",
        inner,
        active="about",
        jsonld=[org_ld()],
    )


def build_guide():
    inner = f'<p class="muted">Last updated: {date.fromisoformat(GUIDE_DATE).strftime("%B %-d, %Y")}</p>' + """
<p class="lead">A good recovery kit is not a pile of heavy hardware. It is a few pieces, rated to work together, that you actually know how to use. Here is what we carry and why.</p>
<h2>1. Know your numbers first</h2>
<p>Every piece of recovery gear has a <strong>breaking strength (BS)</strong> — the most a new item is rated to hold before it fails. Many also have a <strong>working load limit (WLL)</strong>, which is the load you should stay under in normal use. A system is only as strong as its weakest part, so check the rating of your winch, rope, recovery points and every connector in between.</p>
<p>A common rule of thumb is to choose gear with a breaking strength of at least 2–3 times your vehicle's gross weight. Mud, sand and uphill pulls add a lot of extra resistance.</p>
<h2>2. The essentials</h2>
<h3>Soft shackles</h3>
<p>UHMWPE soft shackles connect strap to recovery point, rope to ring, or strap to strap. They are light, do not rust, and carry far less mass than a steel D-ring if something lets go. Carry at least two. For full-size trucks we use the <a class="accent" href="/products/soft-shackles-3-4-in-2-pack/">3/4 in × 24 in shackles (66,200 lb BS)</a>; for UTVs, ATVs and lighter rigs the <a class="accent" href="/products/soft-shackles-1-2-in-2-pack/">1/2 in × 24 in shackles (41,200 lb BS)</a>.</p>
<h3>Tree saver strap</h3>
<p>Never wrap winch rope directly around a tree. A wide <a class="accent" href="/products/tree-saver-strap/">tree saver strap (3.5 in × 8 ft, 36,000 lb BS)</a> spreads the load, protects the bark and your rope, and gives you a clean connection point. Wrap it low on a healthy, solid trunk.</p>
<h3>Recovery ring</h3>
<p>A <a class="accent" href="/products/recovery-ring/">recovery ring (66,000 lb BS, WLL 33,000 lb)</a> does the job of a snatch block for synthetic winch rope: change the pull direction or run a double line to roughly double the pulling force on the vehicle. Use it with a soft shackle and synthetic rope only — never with steel cable.</p>
<h3>Tow strap</h3>
<p>A <a class="accent" href="/products/recovery-tow-strap-20-ft/">tow strap (3.5 in × 20 ft, 36,000 lb BS)</a> is for controlled, steady pulls and towing. It is not a kinetic rope: do not use it for running “snatch” recoveries.</p>
<h2>3. Before every recovery</h2>
<ul>
  <li>Use only rated recovery points. Never a tow ball, bumper, tie-down loop or suspension part.</li>
  <li>Inspect straps, shackles and rope: no cuts, burns, glazed fibers or torn stitching.</li>
  <li>Keep the line straight, avoid sharp edges, and pad edges you cannot avoid.</li>
  <li>Keep everyone out of the line of pull — at least 1.5 times the length of the line away.</li>
  <li>Pull slowly and steadily. Stop and re-rig if anything looks wrong.</li>
</ul>
<h2>4. The simple way to get it all</h2>
<p>Our <a class="accent" href="/products/off-road-recovery-kit/">Off-Road Recovery Kit</a> puts the tree saver, two soft shackles and the recovery ring in one order — the core of a winch rigging setup. Add a tow strap and a pair of 3/4 in shackles and you have the basics for common trail recoveries.</p>
<div class="safety"><strong>Safety</strong>Vehicle recovery can be dangerous. This guide is general information, not training. Read and follow the instructions for your winch, vehicle and every piece of gear, and get hands-on training if you are new to recovery.</div>
"""
    art_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": "Off-Road Recovery Kit Checklist: What to Carry and Why",
        "author": {"@type": "Organization", "name": "ATR", "url": SITE + "/about/"},
        "publisher": {
            "@type": "Organization",
            "name": "ATR",
            "logo": {"@type": "ImageObject", "url": f"{SITE}/img/brand/logo.png"},
        },
        "datePublished": "2026-12-14T09:00:00-08:00",
        "dateModified": GUIDE_DATE + "T09:00:00-08:00",
        "image": f"{SITE}/img/p/kit-1.jpg",
        "mainEntityOfPage": f"{SITE}/guides/off-road-recovery-kit-checklist/",
    }
    simple_page(
        "/guides/off-road-recovery-kit-checklist/",
        "Off-Road Recovery Kit Checklist: What to Carry and Why | ATR",
        "What to put in an off-road recovery kit: soft shackles, tree saver strap, recovery ring and tow strap — ratings explained, how they work together and safety checks before every pull.",
        "Off-road recovery kit checklist",
        "Guide",
        inner,
        active="guide",
        jsonld=[art_ld],
    )


def build_privacy():
    contact = f"<h2>Contact</h2><p>{mail_link()}</p>" if EMAIL else ""
    mail_note = "If you email us, we receive your email address and message and use them only to reply." if EMAIL else ""
    inner = f"""
<p class="muted">Last updated: {POLICY_DATE}</p>
<p>This website, atr-ca.com, is operated by Prosperuss LLC (California, USA). It is an information site about ATR products.</p>
<h2>What we collect</h2>
<p>We do not ask you to create an account, we do not sell anything directly on this site, and we do not use advertising or tracking cookies. {mail_note}</p>
<h2>Hosting</h2>
<p>The site is hosted on GitHub Pages. Like any web server, the host may log technical data such as your IP address for security and reliability. See GitHub's privacy statement for details.</p>
<h2>Links to Amazon</h2>
<p>Buttons marked “Buy on Amazon” take you to Amazon.com. Purchases are made on Amazon and are covered by Amazon's own terms and privacy notice. Our product links include Amazon attribution tags. They report visits and resulting sales in total and do not tell us who you are.</p>
{contact}
"""
    simple_page(
        "/privacy/",
        "Privacy Policy | ATR",
        "Privacy policy for atr-ca.com, the ATR off-road recovery gear website.",
        "Privacy policy",
        "Legal",
        inner,
    )


def build_shop():
    """Real category pages: ads and old Wix category links land here."""
    straps = [p for p in PRODUCTS if p["category"] == "Straps"][::-1]  # tow strap first: the ad link says "Recovery Tow Straps"
    shackles = [p for p in PRODUCTS if p["category"] == "Soft Shackles"]
    pages = [
        ("/shop/", "All ATR Products — Soft Shackles, Straps, Ring & Kit | ATR", "All ATR off-road recovery gear with breaking strength and working load limit in pounds: soft shackles, tree saver, tow strap, recovery ring and kit.",
         "All products", "Seven products for winching, towing and getting unstuck. Compare ratings and sizes here, then buy on Amazon.", PRODUCTS, """
<h2>How to choose</h2>
<ul>
  <li><strong>You have a winch:</strong> start with the <a class="accent" href="/products/off-road-recovery-kit/">recovery kit</a>. It has the tree saver, two shackles and the ring.</li>
  <li><strong>You travel with another vehicle:</strong> take the <a class="accent" href="/products/recovery-tow-strap-20-ft/">20 ft tow strap</a> and a pair of <a class="accent" href="/products/soft-shackles-3-4-in-2-pack/">3/4 in soft shackles</a>.</li>
  <li><strong>You already have a kit:</strong> check your shackles and straps for wear and replace the damaged ones.</li>
</ul>
<p>Not sure about the numbers? Read the <a class="accent" href="/guides/off-road-recovery-kit-checklist/">recovery kit checklist</a>.</p>"""),
        ("/shop/soft-shackles/", "Soft Shackles 3/4 in and 1/2 in, 66,200 and 41,200 lb | ATR", "ATR UHMWPE soft shackles: 3/4 in with 66,200 lb and 1/2 in with 41,200 lb breaking strength, protective sleeves, single or 2-pack.",
         "Soft shackles", "UHMWPE soft shackles with protective sleeves. Lighter than steel D-rings and they do not rust.", shackles, """
<h2>Which size?</h2>
<ul>
  <li><strong>3/4 in × 24 in, orange:</strong> 66,200 lb breaking strength, 22,000 lb working load limit. For full-size trucks and loaded SUVs.</li>
  <li><strong>1/2 in × 24 in, black:</strong> 41,200 lb breaking strength, 13,700 lb working load limit. For UTVs, ATVs, lighter rigs and small recovery points.</li>
</ul>
<h2>Before you use them</h2>
<p>Connect only to smooth, rated recovery points. Keep the sleeve where the rope touches metal, and replace a shackle with cuts, melted fibers or heavy fuzzing.</p>"""),
        ("/shop/straps/", "Tow Strap 20 ft and Tree Saver Strap 8 ft, 36,000 lb | ATR", "ATR 3.5 in polyester straps with 36,000 lb breaking strength: a 20 ft recovery tow strap and an 8 ft tree saver strap.",
         "Recovery and tow straps", "Two 3.5 in polyester straps with 36,000 lb breaking strength. One pulls, the other anchors.", straps, """
<h2>Tow strap or tree saver?</h2>
<ul>
  <li><strong>Tow strap, 20 ft:</strong> links two vehicles for slow, steady pulls and straight-line towing.</li>
  <li><strong>Tree saver, 8 ft:</strong> wraps around a tree as an anchor for your winch and protects the bark.</li>
</ul>
<p>Both are low-stretch straps, not kinetic ropes. Do not use them for jerk or running-start recoveries.</p>"""),
    ]
    for path, title, desc, h1, lead, items, text in pages:
        ld = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": f"ATR {p['name']}", "url": f"{SITE}/products/{p['slug']}/"} for i, p in enumerate(items, 1)]}
        out = head(title, desc, path, og_img=f"/img/p/{items[0]['img']}-1.jpg", jsonld=[ld])
        out += header("shop")
        out += f"""
<div class="page-hero"><div class="wrap"><span class="eyebrow">Shop</span><h1>{e(h1)}</h1><p class="lead">{e(lead)}</p>
<p><a class="accent" href="/shop/">All products</a> · <a class="accent" href="/shop/soft-shackles/">Soft shackles</a> · <a class="accent" href="/shop/straps/">Straps</a> · <a class="accent" href="/products/recovery-ring/">Recovery ring</a> · <a class="accent" href="/products/off-road-recovery-kit/">Recovery kit</a></p></div></div>
<section style="padding-top:40px"><div class="wrap"><h2>Products</h2><div class="grid">{"".join(card(p) for p in items)}</div>
<p class="muted small" style="margin-top:22px">Sold on Amazon.com and shipped by Amazon. {e(RATING_NOTE)}</p></div></section>
<div class="wrap prose" style="padding:10px 0 70px">{text}</div>
"""
        if path == "/shop/":
            out += compare_html()
        out += footer()
        write(path + "index.html", out)


GALLERY = [
    ("strap36/m6-c1", "ATR tow strap attached to a black pickup stuck in desert sand", "Pickup stuck in sand, 20 ft tow strap on the front recovery point"),
    ("treesaver/m6-c2", "Tree saver strap, black soft shackle and recovery ring on a tree with red winch rope", "Tree saver, soft shackle and ring redirecting a winch rope"),
    ("treesaver/m6-c1", "Orange tree saver strap wrapped around a tree trunk", "Tree saver wrapped flat around the trunk"),
    ("strap36/m2-d", "Orange tow strap connected to the rear tow hook of an SUV with a soft shackle", "Tow strap and orange soft shackle on a rear tow hook"),
    ("strap36/m6-c2", "White box truck connected to another truck with an orange tow strap", "Steady towing with a box truck"),
    ("shackle34/m6-c2", "Hands attaching a tow strap to a soft shackle on a red tow hook", "Connecting a strap and a soft shackle to a tow hook"),
    ("shackle12/m2-d", "Black ATR soft shackle on rocks", "1/2 in soft shackle with its sleeve"),
    ("kit/m2-d", "Hand holding a black recovery ring with red winch rope running through it", "Setting the ring before tension. Keep hands clear once the rope is loaded"),
    ("shackle34/m7-d", aplus_text.TEAM_ALT, "Off-road day in the California desert"),
]


def build_gallery():
    import struct

    def size(path):  # width and height of a JPEG
        with open(os.path.join(ROOT, path.lstrip("/")), "rb") as f:
            f.read(2)
            while True:
                marker, length = struct.unpack(">HH", f.read(4))
                if 0xFFC0 <= marker <= 0xFFCF and marker not in (0xFFC4, 0xFFC8, 0xFFCC):
                    _, h, w = struct.unpack(">BHH", f.read(5))
                    return w, h
                f.read(length - 2)

    figs = ""
    for name, alt, caption in GALLERY:
        src = f"/img/aplus/{name}.jpg"
        w, h = size(src)
        figs += (f'<figure style="margin:0 0 34px"><img src="{src}" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy" '
                 f'style="width:100%;height:auto;border-radius:16px"><figcaption class="muted" style="margin-top:8px">{e(caption)}</figcaption></figure>')
    simple_page(
        "/gallery/",
        "Off-Road Gallery: ATR Recovery Gear in Use | ATR",
        "Photos of ATR straps, soft shackles and recovery rings in use: desert sand, trees and steady towing.",
        "ATR gear in use",
        "Gallery",
        f"""<p class="lead">Our straps, shackles and rings on trucks and trees, on the road and in the sand.</p>
{figs}
<p><a class="accent" href="/shop/">See all products</a> · <a class="accent" href="/guides/off-road-recovery-kit-checklist/">Recovery kit checklist</a></p>""",
    )


def build_contact():
    rows = ""
    if EMAIL:
        rows += f"<tr><th scope=\"row\">Email</th><td>{mail_link()}</td></tr>"
    if PHONE:
        rows += f'<tr><th scope="row">Phone</th><td><a class="accent" href="tel:{e(re.sub(r"[^+0-9]", "", PHONE))}">{e(PHONE)}</a></td></tr>'
    rows += f'<tr><th scope="row">Company</th><td>Prosperuss LLC (brand ATR)</td></tr><tr><th scope="row">Address</th><td>{e(ADDRESS)}</td></tr>'
    rows += f'<tr><th scope="row">Store</th><td><a class="accent" href="{e(STORE_URL)}" target="_blank" rel="noopener sponsored">ATR on Amazon</a></td></tr>'
    simple_page(
        "/contact/",
        "Contact ATR | Off-Road Recovery Gear",
        "How to contact ATR (Prosperuss LLC, California) about products and Amazon orders.",
        "Contact us",
        "Contact",
        f"""
<table class="specs"><tbody>{rows}</tbody></table>
<h2>About an order</h2>
<p>Orders are placed and delivered through Amazon. For delivery, returns or a replacement open <strong>Your Orders</strong> on Amazon. To reach us about that order, use “Contact seller” there. More on the <a class="accent" href="/shipping-returns/">shipping and returns page</a>.</p>
<h2>About a product</h2>
<p>{"Write to us with the product name and your vehicle, and tell us what you want to connect to what." if EMAIL else "Use “Contact seller” on Amazon and tell us the product name and your vehicle."} Received something damaged? Do not use it for a recovery.</p>
""",
        jsonld=[org_ld()],
    )


def policy_contact():
    amazon = "For an Amazon order, open <strong>Your Orders</strong> on Amazon, choose the item and use “Contact seller” or “Get help”."
    return f"<h2>Contact</h2><p>{amazon}" + (f" For anything else, write to {mail_link()}." if EMAIL else "") + "</p>"


def build_policies():
    simple_page(
        "/shipping-returns/",
        "Shipping, Returns & Refunds | ATR",
        "How ATR orders are shipped and returned: products are sold on Amazon.com and delivered by Amazon, returns and refunds go through your Amazon order page.",
        "Shipping, returns &amp; refunds",
        "Orders",
        f"""
<p class="muted">Last updated: {POLICY_DATE}</p>
<p class="lead">This website does not take orders or payments. ATR products are sold on Amazon.com and shipped by Amazon, so delivery and returns are handled in your Amazon account.</p>
<h2 id="shipping">Shipping</h2>
<ul>
  <li>Click “Buy on Amazon” on any product page. Amazon shows the price, shipping cost and delivery date for your address before you pay.</li>
  <li>Orders ship from Amazon’s warehouses. Tracking is in <strong>Your Orders</strong> on Amazon.</li>
  <li>If a package is late, lost or damaged, report it from the same order page — Amazon handles the replacement or refund.</li>
</ul>
<h2 id="returns">Returns and refunds</h2>
<ul>
  <li>Start a return in <strong>Your Orders</strong> on Amazon. The return window and return cost are shown on the product page and on your order.</li>
  <li>Refunds are paid by Amazon to your original payment method.</li>
  <li>Received a wrong, damaged or defective item? Do not use it for a recovery. Return it through Amazon and tell us what happened.</li>
  <li>Changed your mind? Please return gear unused. A strap, shackle or ring that has been under load should not go to another driver.</li>
</ul>
{policy_contact()}
""",
    )
    simple_page(
        "/terms/",
        "Terms of Use | ATR",
        "Terms of use for atr-ca.com, the product website of ATR off-road recovery gear by Prosperuss LLC.",
        "Terms of use",
        "Legal",
        f"""
<p class="muted">Last updated: {POLICY_DATE}</p>
<p>This website, atr-ca.com, is run by Prosperuss LLC, a California company that owns the ATR brand. By using the site you agree to these terms.</p>
<h2>What this site is</h2>
<p>The site describes ATR products and explains how to choose and use them. We do not sell or take payments here. Each “Buy on Amazon” button opens the product on Amazon.com. Your purchase is made on Amazon under Amazon’s terms, and the <a class="accent" href="/shipping-returns/">shipping and return rules</a> there apply.</p>
<h2>Prices, ratings and stock</h2>
<p>Prices and star ratings are copied from Amazon on the date shown next to them and can change. The price, stock and delivery date on Amazon at the time you order are the ones that count.</p>
<h2>Safe use</h2>
<p>Vehicle recovery can cause serious injury or death. Use gear only within its stated ratings, with compatible equipment and rated recovery points, and inspect it before every use. Breaking strength is not a working load limit. Information on this site is general and does not replace the product instructions, your vehicle and winch manuals, or hands-on training.</p>
<h2>Content and trademarks</h2>
<p>Text, photos and the ATR logo belong to Prosperuss LLC or are used with permission. Amazon is a trademark of Amazon.com, Inc. or its affiliates.</p>
<h2>Liability and law</h2>
<p>To the extent the law allows, Prosperuss LLC is not responsible for indirect losses caused by misuse, incompatible equipment or ignoring safety instructions. Nothing here limits rights that consumers have by law. California law applies to these terms.</p>
{policy_contact()}
""",
    )
    simple_page(
        "/accessibility/",
        "Accessibility | ATR",
        "How we make atr-ca.com easier to use for everyone: keyboard, text descriptions, phones.",
        "Accessibility",
        "Legal",
        f"""
<p class="muted">Last updated: {POLICY_DATE}</p>
<p>We want everyone to be able to use atr-ca.com. We use the Web Content Accessibility Guidelines (WCAG) 2.1 AA as our guide. We have not had the site certified, so some parts may still need work.</p>
<h2>What we do</h2>
<ul>
  <li>Pages work with a keyboard and have a “Skip to content” link.</li>
  <li>Photos that carry information have text descriptions.</li>
  <li>Text can be enlarged in the browser, and pages adapt to phones.</li>
  <li>Prices, ratings and sizes are written as text, not only shown in pictures.</li>
</ul>
<p>Product pages on Amazon follow Amazon’s own accessibility rules.</p>
{policy_contact()}
""",
    )


def build_404():
    out = head("Page not found | ATR", "This page does not exist.", "/404.html").replace(
        "<meta charset", '<meta name="robots" content="noindex">\n<meta charset', 1)
    out += header()
    out += """<div class="page-hero"><div class="wrap"><span class="eyebrow">404</span><h1>Stuck? This page doesn't exist.</h1>
<p class="lead">Let's get you back on the trail.</p><a class="btn btn-amazon" href="/">Go to the homepage</a></div></div><div style="height:80px"></div>"""
    out += footer()
    write("404.html", out)


LASTMOD_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lastmod.json")


def lastmod(url):
    """Date when the page itself changed: header, footer, style and the "checked on" dates do not count."""
    page = RAW[url.lstrip("/") + "index.html"]
    page = re.search(r"(?s)<title>.*?</title>", page)[0] + "".join(re.findall(r"(?s)<script type=.application/ld.*?</script>", page)) \
        + page.split('<main id="main">')[1].split("<footer")[0]
    if price_date_text():
        page = page.replace(price_date_text(), "")
    mark = hashlib.md5(page.encode()).hexdigest()
    if LASTMOD.get(url, {}).get("mark") != mark:
        LASTMOD[url] = {"mark": mark, "date": TODAY}
    return LASTMOD[url]["date"]


LASTMOD = json.load(open(LASTMOD_PATH, encoding="utf-8")) if os.path.exists(LASTMOD_PATH) else {}


def build_meta():
    urls = ["/", "/about/", "/guides/off-road-recovery-kit-checklist/", "/privacy/",
            "/shipping-returns/", "/terms/", "/accessibility/", "/gallery/", "/contact/",
            "/shop/", "/shop/soft-shackles/", "/shop/straps/"] + [
        f"/products/{p['slug']}/" for p in PRODUCTS
    ]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(
        f"  <url><loc>{SITE}{u}</loc><lastmod>{lastmod(u)}</lastmod></url>\n" for u in urls
    )
    sm += "</urlset>\n"
    write("sitemap.xml", sm)
    with open(LASTMOD_PATH, "w", encoding="utf-8") as f:
        json.dump(LASTMOD, f, indent=1)
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    # CNAME is added only when atr-ca.com DNS points to GitHub Pages (ATR_CUSTOM_DOMAIN=1)
    if os.environ.get("ATR_CUSTOM_DOMAIN") == "1":
        write("CNAME", "atr-ca.com")
    elif os.path.exists(os.path.join(ROOT, "CNAME")):
        os.remove(os.path.join(ROOT, "CNAME"))


# Old Wix addresses (Google, ads, bookmarks) -> pages of this site. GitHub Pages serves /x from x.html.
OLD_URLS = {
    "about-us": "/about/",
    "privacy-policy": "/privacy/",
    "terms-and-conditions": "/terms/",
    "shipping-policy": "/shipping-returns/",
    "refund-policy": "/shipping-returns/",
    "accessibility-statement": "/accessibility/",
    "blank": "/gallery/",  # "ATR Off-Road Gallery" sitelink in Google Ads
    "search": "/shop/",
    "category/all-products": "/shop/",
    "category/best-sellers": "/shop/",
    "category/product-for-home-page": "/shop/",
    "category/artisanal": "/shop/soft-shackles/",  # Wix name of "Soft Shackles"
    "category/soft-shakles": "/shop/soft-shackles/",
    "category/active-qx": "/shop/straps/",  # "Recovery Tow Straps" sitelink in Google Ads
    "category/tow-straps": "/shop/straps/",
    "category/recovery-rings": "/products/recovery-ring/",
    "category/off-road-kits": "/products/off-road-recovery-kit/",
    "product-page/atr-off-road-recovery-kit-36-000-lb": "/products/off-road-recovery-kit/",
    "product-page/atr-recovery-ring-66-000-lb": "/products/recovery-ring/",
    "product-page/atr-recovery-tow-strap-22-200-lb": "/shop/straps/",
    "product-page/atr-recovery-tow-strap-36-000-lb": "/products/recovery-tow-strap-20-ft/",
    "product-page/recovery-tow-rope-36-000-lbs": "/products/recovery-tow-strap-20-ft/",
    "product-page/atr-soft-shackle-66-200-lb-orange": "/products/soft-shackle-3-4-in-single/",
    "product-page/atr-soft-shackles-2-pack-41-200-lb-black": "/products/soft-shackles-1-2-in-2-pack/",
    "product-page/atr-soft-shackles-2-pack-66-200-lb-orange": "/products/soft-shackles-3-4-in-2-pack/",
    "product-page/kinetik-tow-rope-36-000-lbs": "/products/soft-shackles-3-4-in-2-pack/",  # the soft shackle ad uses this address
    "product-page/atr-tree-saver-strap-36-000-lb": "/products/tree-saver-strap/",
    "product-page/tree-saver-rope-36-000-lbs": "/products/tree-saver-strap/",
}


def build_old_urls():
    """Old Wix addresses show the full page itself (canonical points to the new address).

    Not an instant redirect: ads and search bots get real content and a plain 200 on the exact URL.
    Both forms work: /about-us and /about-us/.
    """
    for old, new in OLD_URLS.items():
        page = RAW[new.split("#")[0].lstrip("/") + "index.html"]
        write(old + ".html", page)
        write(old + "/index.html", page)


if __name__ == "__main__":
    build_home()
    for p in PRODUCTS:
        build_product(p)
    build_about()
    build_guide()
    build_shop()
    build_gallery()
    build_contact()
    build_privacy()
    build_policies()
    build_404()
    build_meta()
    build_old_urls()
    print(
        "built",
        len(PRODUCTS),
        "products",
        "(contact email: " + ("set" if EMAIL else "not set") + ")",
    )
