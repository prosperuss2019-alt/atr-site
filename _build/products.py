"""Product data for atr-ca.com. Source of facts:
- Amazon project: .business/products/overview.md, data/manual/products.csv (ASIN, sizes, ratings in lb)
- Old Wix site copy (backup .business/assets/wix-site-backup-2026-12-14), already written to Amazon-safe rules.
Prices are NOT shown on purpose: they change on Amazon; the site sends buyers to Amazon for the current price.
Add Amazon Attribution tags later in AMAZON_TAGS (Brand Referral Bonus) — one per product.
"""

PARENT_ASIN = "B0FYN3WKV4"

# Fill with Amazon Attribution query strings, e.g. "maas=...&ref_=...". Empty = plain /dp/ link.
AMAZON_TAGS = {}


def amazon_url(asin):
    tag = AMAZON_TAGS.get(asin, "")
    return f"https://www.amazon.com/dp/{asin}" + (f"?{tag}" if tag else "")


SAFETY_SHACKLE = (
    "Connect only to smooth, compatible, properly rated recovery points. Avoid sharp edges, side loading, "
    "knots and shock loads beyond the complete system's rating. Inspect the rope, knot and sleeve before every use "
    "and replace the shackle if you find cuts, glazing, melted fibers, heavy abrasion or deformation. "
    "The published rating is maximum breaking strength, not a working load limit."
)
SAFETY_STRAP = (
    "This is a tow/recovery strap, not a kinetic rope. Do not use it for shock-loaded snatch recoveries. "
    "Never attach to a tow ball, bumper, suspension part or unrated point. Use compatible rated connectors, "
    "remove twists, keep bystanders clear, and inspect the webbing and loops before every use. "
    "The published rating is breaking strength, not a working load limit."
)

ORIGIN = "Designed by ATR in California. Manufactured overseas, then inspected in California and field-tested off-road."

PRODUCTS = [
    {
        "slug": "soft-shackles-3-4-in-2-pack",
        "asin": "B0FRNKQZBG",
        "category": "Soft Shackles",
        "name": "Soft Shackles 3/4 in × 24 in, 2-Pack",
        "short": "Two orange UHMWPE soft shackles with protective sleeves — our go-to connection for winching and recovery.",
        "img": "shackle34",
        "n": 8,
        "chips": ["66,200 lb breaking strength", "3/4 in × 24 in", "2-pack"],
        "specs": [
            ("Breaking strength", "66,200 lb each"),
            ("Size", "3/4 in × 24 in"),
            ("Material", "UHMWPE synthetic fiber"),
            ("Protection", "Abrasion sleeve on each shackle"),
            ("In the box", "2 shackles + storage bag"),
            ("Color", "Orange"),
        ],
        "body": [
            "This two-pack of ATR Soft Shackles is made from UHMWPE synthetic fiber. Each orange shackle measures 3/4 in × 24 in and has a published 66,200 lb breaking-strength rating.",
            "Protective sleeves help reduce abrasion at connection points, while the lightweight design avoids the weight and hard edges of steel hardware. Flexible loops are quick to install and compact enough for a truck, SUV, UTV or ATV recovery kit.",
        ],
        "safety": SAFETY_SHACKLE,
        "featured": True,
    },
    {
        "slug": "soft-shackles-1-2-in-2-pack",
        "asin": "B0FRNK2Z4C",
        "category": "Soft Shackles",
        "name": "Soft Shackles 1/2 in × 24 in, 2-Pack",
        "short": "A lighter black 2-pack for UTVs, ATVs and mid-size rigs — same sleeve protection, easy to stash.",
        "img": "shackle12",
        "n": 7,
        "chips": ["41,200 lb breaking strength", "1/2 in × 24 in", "2-pack"],
        "specs": [
            ("Breaking strength", "41,200 lb each"),
            ("Size", "1/2 in × 24 in"),
            ("Material", "UHMWPE synthetic fiber"),
            ("Protection", "Abrasion sleeve on each shackle"),
            ("In the box", "2 shackles + storage bag"),
            ("Color", "Black"),
        ],
        "body": [
            "This two-pack of ATR Soft Shackles is made from UHMWPE synthetic fiber. Each black shackle measures 1/2 in × 24 in and has a published 41,200 lb breaking-strength rating.",
            "Protective sleeves help reduce abrasion at connection points, while the lightweight design avoids the weight and hard edges of steel hardware. Flexible loops are quick to install and compact enough for a truck, SUV, UTV or ATV recovery kit.",
        ],
        "safety": SAFETY_SHACKLE,
    },
    {
        "slug": "soft-shackle-3-4-in-single",
        "asin": "B0DWZ85WHQ",
        "category": "Soft Shackles",
        "name": "Soft Shackle 3/4 in × 24 in, Single",
        "short": "One heavy-duty orange shackle with sleeve — add a spare to the kit you already carry.",
        "img": "shackle1",
        "n": 8,
        "chips": ["66,200 lb breaking strength", "3/4 in × 24 in", "1 shackle"],
        "specs": [
            ("Breaking strength", "66,200 lb"),
            ("Size", "3/4 in × 24 in"),
            ("Material", "UHMWPE synthetic fiber"),
            ("Protection", "Abrasion sleeve"),
            ("In the box", "1 shackle + storage bag"),
            ("Color", "Orange"),
        ],
        "body": [
            "The ATR Soft Shackle is made from UHMWPE synthetic fiber and measures 3/4 in × 24 in. This package includes one orange shackle with a published 66,200 lb breaking-strength rating.",
            "A protective sleeve helps reduce abrasion at the connection point, while the lightweight design avoids the weight and hard edges of steel hardware. The flexible loop is quick to install and compact enough for a truck, SUV, UTV or ATV recovery kit.",
        ],
        "safety": SAFETY_SHACKLE,
    },
    {
        "slug": "off-road-recovery-kit",
        "asin": "B0G175WGGJ",
        "category": "Recovery Kits",
        "name": "Off-Road Recovery Kit: Tree Saver, 2 Soft Shackles & Recovery Ring",
        "short": "A complete metal-free winch rigging set in one order: anchor, connections and a pulley-style ring.",
        "img": "kit",
        "n": 7,
        "chips": ["4-piece kit", "Tree saver 36,000 lb", "Ring 66,000 lb"],
        "specs": [
            ("Tree saver", "3.5 in × 8 ft, 36,000 lb breaking strength"),
            ("Soft shackles", "2 × 1/2 in × 24 in, 41,200 lb each"),
            ("Recovery ring", "Aluminum, 66,000 lb breaking strength"),
            ("Use with", "Synthetic winch rope only"),
        ],
        "body": [
            "Build a lightweight, metal-free recovery connection for off-road winching. The kit includes one 3.5 in × 8 ft tree saver strap rated at 36,000 lb breaking strength, two 1/2 in × 24 in soft shackles rated at 41,200 lb breaking strength each, and one aluminum recovery ring rated at 66,000 lb breaking strength.",
            "The wide polyester tree saver helps distribute the load around an approved anchor. The UHMWPE soft shackles provide quick connections without heavy steel hardware, while the recovery ring redirects synthetic winch rope with low friction. Compact components fit easily in a truck, SUV, UTV or ATV recovery bag.",
        ],
        "safety": "Use only with compatible, properly rated recovery points and synthetic winch rope. Never use the recovery ring with steel wire rope. Inspect every component before use and replace any item showing cuts, abrasion, deformation or heat damage. Published ratings are breaking-strength ratings, not working load limits.",
        "featured": True,
    },
    {
        "slug": "recovery-ring",
        "asin": "B0G1QBJR2C",
        "category": "Recovery Rings",
        "name": "Recovery Ring for Synthetic Winch Rope",
        "short": "A compact aluminum alternative to a steel snatch block — double your pull or change direction.",
        "img": "ring",
        "n": 7,
        "chips": ["66,000 lb breaking strength", "WLL 33,000 lb", "Aluminum"],
        "specs": [
            ("Breaking strength", "66,000 lb"),
            ("Working load limit", "33,000 lb"),
            ("Material", "Machined aluminum"),
            ("Use with", "Synthetic winch rope + soft shackle"),
        ],
        "body": [
            "Redirect synthetic winch rope with a compact, lightweight alternative to a traditional steel snatch block. The ATR Recovery Ring is machined from aluminum and rated at 66,000 lb breaking strength for compatible off-road recovery systems.",
            "Pass a properly rated soft shackle through the center opening and run synthetic winch rope through the smooth outer groove. Under steady tension, the ring self-aligns inside the shackle; it does not need to spin like a bearing pulley.",
        ],
        "safety": "For synthetic winch rope only — never use steel wire rope. Maintain controlled tension, use compatible rated recovery points, keep people clear of the load path, and inspect the ring, shackle and rope before every recovery.",
    },
    {
        "slug": "tree-saver-strap",
        "asin": "B0F56T3QTY",
        "category": "Straps",
        "name": "Tree Saver Strap 3.5 in × 8 ft",
        "short": "Wide anchor strap that protects the tree and spreads the load when you winch.",
        "img": "treesaver",
        "n": 9,
        "chips": ["36,000 lb breaking strength", "3.5 in × 8 ft", "Storage bag"],
        "specs": [
            ("Breaking strength", "36,000 lb"),
            ("Size", "3.5 in × 8 ft"),
            ("Material", "Polyester webbing"),
            ("Ends", "Reinforced loops"),
            ("In the box", "1 strap + storage bag"),
        ],
        "body": [
            "The ATR Tree Saver Strap is a 3.5 in × 8 ft polyester anchor strap with a published 36,000 lb breaking-strength rating. Its wide webbing wraps around an appropriate tree or compatible anchor to create a winch connection while distributing the load over a broader area than a narrow line.",
            "Reinforced loop ends connect with compatible rated soft shackles or recovery hardware. The polyester webbing is designed for outdoor use and packs compactly into a truck, SUV, UTV or ATV recovery kit.",
        ],
        "safety": "Use only on a healthy, appropriately sized anchor and follow local land-use rules. Do not tie knots, attach to sharp edges or use the strap as a kinetic recovery rope. Keep the strap flat, use properly rated connectors, keep people clear of the load path, and inspect the webbing and stitching before every use.",
    },
    {
        "slug": "recovery-tow-strap-20-ft",
        "asin": "B0F56MDS22",
        "category": "Straps",
        "name": "Recovery Tow Strap 3.5 in × 20 ft",
        "short": "Heavy-duty polyester tow strap with reinforced loops and an ATR storage bag.",
        "img": "strap36",
        "n": 9,
        "chips": ["36,000 lb breaking strength", "3.5 in × 20 ft", "Storage bag"],
        "specs": [
            ("Breaking strength", "36,000 lb"),
            ("Size", "3.5 in × 20 ft"),
            ("Material", "Polyester webbing"),
            ("Ends", "Reinforced loops"),
            ("In the box", "1 strap + ATR storage bag"),
        ],
        "body": [
            "The ATR Recovery Tow Strap is a 3.5 in × 20 ft polyester strap with a published 36,000 lb breaking-strength rating. Reinforced loop ends provide simple connections to compatible, properly rated recovery points for controlled towing and straight-line vehicle recovery.",
            "Wide polyester webbing helps distribute the load and limits stretch compared with a kinetic recovery rope. The abrasion-resistant construction is designed for repeated outdoor use and rolls compactly for storage.",
        ],
        "safety": SAFETY_STRAP,
    },
]
