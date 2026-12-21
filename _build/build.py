"""Builds the static site atr-ca.com into the repo root.
Run: ATR_CONTACT_EMAIL=<address to publish> python3 _build/build.py
Without ATR_CONTACT_EMAIL the site shows no email, only "Contact seller" on Amazon.
"""

import html
import json
import re
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(__file__))
from products import PRODUCTS, ORIGIN, amazon_url, MAIN_ASIN, COMPARE, COMPARE_ROWS, RATINGS, RATINGS_DATE  # noqa: E402
import csv  # noqa: E402
import glob  # noqa: E402

PARENT_ASIN = MAIN_ASIN  # header / CTA buttons: main product with its Attribution tag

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


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://atr-ca.com"
EMAIL = os.environ.get("ATR_CONTACT_EMAIL", "").strip()
TODAY = date.today().isoformat()
e = html.escape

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
<link rel="icon" type="image/png" href="/img/brand/moose.png">
<link rel="apple-touch-icon" href="/img/brand/moose.png">
<link rel="stylesheet" href="/assets/site.css">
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
    <a class="brand" href="/" aria-label="ATR home"><img src="/img/brand/logo-sm.png" alt="ATR" width="128" height="44"></a>
    <button class="menu-toggle" aria-expanded="false" aria-controls="nav">Menu</button>
    <nav class="nav" id="nav" aria-label="Main">
      {nav("/#shop", "Shop", "shop")}
      {nav("/products/off-road-recovery-kit/", "Recovery Kit", "kit")}
      {nav("/guides/off-road-recovery-kit-checklist/", "Guide", "guide")}
      {nav("/about/", "About", "about")}
      <a class="btn btn-amazon btn-sm" href="{e(amazon_url(PARENT_ASIN))}" target="_blank" rel="noopener sponsored">ATR on Amazon {AMZ_ICON}</a>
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
    return f"""</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <img src="/img/brand/logo-sm.png" alt="ATR" width="128" height="44">
        <p>Off-road recovery gear with honest ratings. Born in California, est. 2019.</p>
      </div>
      <div>
        <h4>Shop</h4>
        <ul>
          <li><a href="/products/soft-shackles-3-4-in-2-pack/">Soft shackles</a></li>
          <li><a href="/products/off-road-recovery-kit/">Recovery kit</a></li>
          <li><a href="/products/recovery-ring/">Recovery ring</a></li>
          <li><a href="/products/tree-saver-strap/">Tree saver</a></li>
          <li><a href="/products/recovery-tow-strap-20-ft/">Tow strap</a></li>
        </ul>
      </div>
      <div>
        <h4>Learn</h4>
        <ul>
          <li><a href="/guides/off-road-recovery-kit-checklist/">Recovery kit checklist</a></li>
          <li><a href="/#faq">FAQ</a></li>
          <li><a href="/about/">About ATR</a></li>
        </ul>
      </div>
      <div>
        <h4>Contact</h4>
        <ul>
          {contact}
          <li>Prosperuss LLC<br>California, USA</li>
        </ul>
      </div>
    </div>
    <div class="legal">
      <span>© {date.today().year} Prosperuss LLC. ATR is a brand of Prosperuss LLC.</span>
      <span><a href="/privacy/">Privacy</a> · Amazon and the Amazon logo are trademarks of Amazon.com, Inc. or its affiliates.</span>
    </div>
  </div>
</footer>
<script src="/assets/site.js" defer></script>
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
    rows += '<tr><th scope="row">Works with recovery ring</th>' + "".join(td(p, "✓") for p in cols) + "</tr>"
    rows += '<tr><th scope="row"></th>' + "".join(td(p, amz_btn(p["asin"], "Buy", "btn btn-amazon btn-sm")) for p in cols) + "</tr>"
    note = ""
    if PRICES:
        note = f'<p class="muted small">Prices as shown on Amazon on {e(price_date_text())}. Check Amazon for the current price.</p>'
    return f"""<section class="band" aria-labelledby="cmp-title">
  <div class="wrap">
    <div class="section-head"><div><span class="eyebrow">{e(eyebrow)}</span><h2 id="cmp-title">{e(title)}</h2></div>
    <p class="muted">Breaking strength, size and best use for every ATR product. Scroll sideways on a phone.</p></div>
    <div class="table-scroll"><table class="compare compare-wide"><thead><tr><th scope="col"></th>{head_cells}</tr></thead><tbody>{rows}</tbody></table></div>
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
            parts.append(f'<section class="ap-section"><div class="wrap"><h2>{e(m["headline"])}</h2>'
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
        return f'{m.group(1)}="{rel or "./"}'

    return re.sub(r'\b(href|src|data-src)="/(?!/)([^"]*)', fix, content)


def write(path, content):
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
            "Breaking strength (BS) is the load at which a new item fails in testing. It is not the load you should work at. For everyday use, stay well below it and follow the working load limit (WLL) where it is stated — for example, our recovery ring is rated BS 66,000 lb and WLL 33,000 lb.",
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
        "url": SITE,
    }

    out = head(
        "ATR Off-Road Recovery Gear — Soft Shackles, Tree Savers, Tow Straps & Recovery Rings",
        "ATR makes off-road recovery gear with honest ratings: UHMWPE soft shackles up to 66,200 lb, tree saver and tow straps, aluminum recovery ring and a complete recovery kit. Inspected in California, sold on Amazon.",
        "/",
        jsonld=[org_ld(), web_ld, faq_ld],
    )
    out += header()
    out += f"""
<section class="hero" aria-labelledby="hero-title">
  <div class="hero-bg"><img src="/img/brand/hero.jpg" alt="Black pickup truck stuck to the axles in desert sand" width="2000" height="1500" fetchpriority="high"></div>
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
      <div><strong>Honest numbers</strong><p>Breaking strength on every product, plus working load limit where it applies. No “unbreakable” claims.</p></div>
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
    <div class="feature-media"><img src="/img/p/kit-1.jpg" alt="ATR recovery kit: orange tree saver strap, two black soft shackles and a black aluminum recovery ring" width="1200" height="1185" loading="lazy"></div>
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
        <tr><th scope="row">If something fails</th><td class="good">Light rope carries little energy</td><td>Heavy metal can become a projectile</td></tr>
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
      <p class="muted">We are a small, owner-run company. Every batch is inspected in California, and the gear rides in our own trucks on desert trails.</p>
      <a class="btn btn-ghost" href="/about/">Our story</a>
    </div>
    <div class="facts">
      <div><strong>2019</strong><span>The ATR idea is born in California</span></div>
      <div><strong>66,200 lb</strong><span>Breaking strength of our 3/4 in soft shackle</span></div>
      <div><strong>7</strong><span>Products that fit one recovery kit</span></div>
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
    {amz_btn(PARENT_ASIN, "Shop ATR on Amazon", "btn")}
  </div>
</section>
"""
    out += footer()
    write("index.html", out)


def build_product(p):
    path = f"/products/{p['slug']}/"
    imgs = [f"/img/p/{p['img']}-{i}.jpg" for i in range(1, p["n"] + 1)]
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
    title = f"ATR {p['name']} | Off-Road Recovery Gear"
    desc = f"ATR {p['name']}: {', '.join(p['chips'])}. {p['short']} Buy on Amazon."
    product_ld = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": f"ATR {p['name']}",
        "brand": {"@type": "Brand", "name": "ATR"},
        "description": " ".join(p["body"]),
        "image": [SITE + i for i in imgs[:4]],
        "sku": p["asin"],
        "url": SITE + path,
        "category": p["category"],
        "manufacturer": {"@type": "Organization", "name": "Prosperuss LLC"},
    }
    crumbs_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {
                "@type": "ListItem",
                "position": 2,
                "name": p["category"],
                "item": SITE + "/#shop",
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/#shop">{e(p["category"])}</a> / <span aria-current="page">{e(p["name"])}</span></nav>
  <div class="product">
    <div>
      <div class="gallery-main"><img id="main-photo" src="{imgs[0]}" alt="ATR {e(p["name"])}" width="1200" height="1200"></div>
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
        <small>Sold and shipped through Amazon. The price shown was checked on {e(price_date_text())}; the current price, delivery date and reviews are on the Amazon page.</small>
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
<p class="lead">ATR is an off-road recovery brand from California. The idea was born in 2019, and the company behind it — Prosperuss LLC — has been registered in California since 2020.</p>
<img src="/img/aplus/brand/m1-d.jpg" alt="ATR off-road accessories — desert trail in California" width="1464" height="625" style="border-radius:16px;margin:10px 0 30px" loading="lazy">
<h2>Why we started</h2>
<p>Anyone who has spent a day digging a truck out of sand knows the feeling: you need gear you can trust, and you need to know what it is actually rated for. Too many recovery products hide behind vague words like “heavy duty”. We print breaking strength in pounds, state the working load limit where it applies, and put safety notes on every product.</p>
<h2>How we make it</h2>
<ul>
  <li><strong>Designed in California.</strong> Sizes and ratings are chosen to work together as one kit: tree saver, soft shackles, recovery ring and tow strap.</li>
  <li><strong>Inspected in California.</strong> Our products are manufactured overseas. Every batch is checked here before it goes to Amazon.</li>
  <li><strong>Field-tested.</strong> The gear rides in our own trucks and is used on desert trails in the Mojave.</li>
</ul>
<img src="/img/aplus/shackle34/m7-d.jpg" alt="The ATR team with their trucks in the California desert" width="1464" height="600" style="border-radius:16px;margin:20px 0 30px" loading="lazy">
<h2>Why Amazon</h2>
<p>We sell through Amazon so you get fast delivery, easy returns and real customer reviews in one place. Every “Buy on Amazon” button on this site takes you straight to the product.</p>
<h2>Contact</h2>
<p>{contact}For an Amazon order, the fastest way is the “Contact seller” link on your Amazon order page.</p>
"""
    simple_page(
        "/about/",
        "About ATR — Off-Road Recovery Gear from California",
        "ATR is a small California off-road recovery brand, est. 2019: honest breaking-strength ratings, gear inspected in California and field-tested in the Mojave.",
        "Honest gear for getting unstuck",
        "About ATR",
        inner,
        active="about",
        jsonld=[org_ld()],
    )


def build_guide():
    inner = """
<p class="lead">A good recovery kit is not a pile of heavy hardware. It is a few pieces, rated to work together, that you actually know how to use. Here is what we carry and why.</p>
<h2>1. Know your numbers first</h2>
<p>Every piece of recovery gear has a <strong>breaking strength (BS)</strong> — the load at which a new item fails in testing. Many also have a <strong>working load limit (WLL)</strong>, which is the load you should stay under in normal use. A system is only as strong as its weakest part, so check the rating of your winch, rope, recovery points and every connector in between.</p>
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
<p>Our <a class="accent" href="/products/off-road-recovery-kit/">Off-Road Recovery Kit</a> puts the tree saver, two soft shackles and the recovery ring in one order — the core of a winch rigging setup. Add a tow strap and a pair of 3/4 in shackles and you are covered for most trail recoveries.</p>
<div class="safety"><strong>Safety</strong>Vehicle recovery can be dangerous. This guide is general information, not training. Read and follow the instructions for your winch, vehicle and every piece of gear, and get hands-on training if you are new to recovery.</div>
"""
    art_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": "Off-Road Recovery Kit Checklist: What to Carry and Why",
        "author": {"@type": "Organization", "name": "ATR"},
        "publisher": {
            "@type": "Organization",
            "name": "ATR",
            "logo": {"@type": "ImageObject", "url": f"{SITE}/img/brand/logo.png"},
        },
        "datePublished": "2026-12-14",
        "dateModified": TODAY,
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
    inner = f"""
<p class="muted">Last updated: December 14, 2026</p>
<p>This website, atr-ca.com, is operated by Prosperuss LLC (California, USA). It is an information site about ATR products.</p>
<h2>What we collect</h2>
<p>We do not ask you to create an account, we do not sell anything directly on this site, and we do not use advertising or tracking cookies. If you email us, we receive your email address and message and use them only to reply.</p>
<h2>Hosting</h2>
<p>The site is hosted on GitHub Pages. Like any web server, the host may log technical data such as your IP address for security and reliability. See GitHub's privacy statement for details.</p>
<h2>Links to Amazon</h2>
<p>Buttons marked “Buy on Amazon” take you to Amazon.com. Purchases are made on Amazon and are covered by Amazon's own terms and privacy notice. Some links may include Amazon attribution parameters that tell us how many visitors came from this site; they do not give us your personal data.</p>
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


def build_404():
    out = head("Page not found | ATR", "This page does not exist.", "/404.html")
    out += header()
    out += """<div class="page-hero"><div class="wrap"><span class="eyebrow">404</span><h1>Stuck? This page doesn't exist.</h1>
<p class="lead">Let's get you back on the trail.</p><a class="btn btn-amazon" href="/">Go to the homepage</a></div></div><div style="height:80px"></div>"""
    out += footer()
    write("404.html", out)


def build_meta():
    urls = ["/", "/about/", "/guides/off-road-recovery-kit-checklist/", "/privacy/"] + [
        f"/products/{p['slug']}/" for p in PRODUCTS
    ]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(
        f"  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls
    )
    sm += "</urlset>\n"
    write("sitemap.xml", sm)
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    # CNAME is added only when atr-ca.com DNS points to GitHub Pages (ATR_CUSTOM_DOMAIN=1)
    if os.environ.get("ATR_CUSTOM_DOMAIN") == "1":
        write("CNAME", "atr-ca.com\n")
    elif os.path.exists(os.path.join(ROOT, "CNAME")):
        os.remove(os.path.join(ROOT, "CNAME"))


# Old Wix addresses (Google, ads, bookmarks) -> pages of this site. GitHub Pages serves /x from x.html.
OLD_URLS = {
    "about-us": "/about/",
    "privacy-policy": "/privacy/",
    "category/all-products": "/#shop",
    "product-page/atr-off-road-recovery-kit-36-000-lb": "/products/off-road-recovery-kit/",
    "product-page/atr-recovery-ring-66-000-lb": "/products/recovery-ring/",
    "product-page/atr-recovery-tow-strap-22-200-lb": "/products/recovery-tow-strap-20-ft/",
    "product-page/atr-recovery-tow-strap-36-000-lb": "/products/recovery-tow-strap-20-ft/",
    "product-page/atr-soft-shackle-66-200-lb-orange": "/products/soft-shackle-3-4-in-single/",
    "product-page/atr-soft-shackles-2-pack-41-200-lb-black": "/products/soft-shackles-1-2-in-2-pack/",
    "product-page/atr-soft-shackles-2-pack-66-200-lb-orange": "/products/soft-shackles-3-4-in-2-pack/",
    "product-page/atr-tree-saver-strap-36-000-lb": "/products/tree-saver-strap/",
}


def build_redirects():
    for old, new in OLD_URLS.items():
        rel = "../" * old.count("/") + new.lstrip("/")
        write(old + ".html", f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>ATR</title>
<link rel="canonical" href="{SITE}{new.split("#")[0]}">
<meta http-equiv="refresh" content="0; url={rel}">
</head><body><p>This page has moved: <a href="{rel}">continue to ATR</a>.</p></body></html>
''')


if __name__ == "__main__":
    build_home()
    for p in PRODUCTS:
        build_product(p)
    build_about()
    build_guide()
    build_privacy()
    build_404()
    build_meta()
    build_redirects()
    print(
        "built",
        len(PRODUCTS),
        "products",
        "(contact email: " + ("set" if EMAIL else "not set") + ")",
    )
