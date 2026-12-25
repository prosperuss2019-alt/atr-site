"""Product data for atr-ca.com. Source of facts:
- Amazon project: .business/products/overview.md, data/manual/products.csv (ASIN, sizes, ratings in lb)
- Old Wix site copy (backup .business/assets/wix-site-backup-2026-12-14), already written to Amazon-safe rules.
Prices come from the last SP-API snapshot and are shown with their date.
Working load limits: values from our own Amazon listing images (shackles, straps) and the ring marking.
Add Amazon Attribution tags later in AMAZON_TAGS (Brand Referral Bonus) — one per product.
"""

PARENT_ASIN = "B0FYN3WKV4"

# Fill with Amazon Attribution query strings, e.g. "maas=...&ref_=...". Empty = plain /dp/ link.
AMAZON_TAGS = {
    # Amazon Attribution campaign "Website atr-ca.com" (id 577217532021956117), publisher atr-ca.com, created 2026-12-14
    "B0FRNKQZBG": "maas=maas_adg_8B8BB3C9F2BBB6A327E2D13452DE1490_afap_abs&ref_=aa_maas&tag=maas",
    "B0DWZ85WHQ": "maas=maas_adg_93439B6AA579D140286735FD8F451B52_afap_abs&ref_=aa_maas&tag=maas",
    "B0FRNK2Z4C": "maas=maas_adg_1C61A28F54CCAB8F9FC8B226608C6183_afap_abs&ref_=aa_maas&tag=maas",
    "B0G175WGGJ": "maas=maas_adg_984176D2F42754583F88FB59ECF0A47A_afap_abs&ref_=aa_maas&tag=maas",
    "B0G1QBJR2C": "maas=maas_adg_C3E74DD1BF10ABE578DE5871D8A0EA4D_afap_abs&ref_=aa_maas&tag=maas",
    "B0F56T3QTY": "maas=maas_adg_6FC1A571C365BBC659E092CA51F79342_afap_abs&ref_=aa_maas&tag=maas",
    "B0F56MDS22": "maas=maas_adg_098DFAC9CFBE1B6A5FB20B1B8BB0D414_afap_abs&ref_=aa_maas&tag=maas",
}
# Header / "Shop ATR on Amazon" buttons go to the main product with its tag (the parent ASIN has no tag).
MAIN_ASIN = "B0FRNKQZBG"


def amazon_url(asin):
    tag = AMAZON_TAGS.get(asin, "")
    return f"https://www.amazon.com/dp/{asin}" + (f"?{tag}" if tag else "")


SAFETY_SHACKLE = (
    "Connect only to smooth, compatible, properly rated recovery points. Avoid sharp edges, side loading, "
    "knots and shock loads beyond the complete system's rating. Inspect the rope, knot and sleeve before every use "
    "and replace the shackle if you find cuts, glazing, melted fibers, heavy abrasion or deformation. "
    "The breaking strength is the maximum of a new shackle; stay under the working load limit (WLL) in normal use."
)
SAFETY_STRAP = (
    "This is a tow/recovery strap, not a kinetic rope. Do not use it for shock-loaded snatch recoveries. "
    "Never attach to a tow ball, bumper, suspension part or unrated point. Use compatible rated connectors, "
    "remove twists, keep bystanders clear, and inspect the webbing and loops before every use. "
    "The breaking strength is the maximum of a new strap; stay under the working load limit (WLL) in normal use."
)

ORIGIN = "Designed by ATR in California. Manufactured overseas, then assembled and inspected in California and field-tested off-road."

PRODUCTS = [
    {
        "slug": "soft-shackles-3-4-in-2-pack",
        "asin": "B0FRNKQZBG",
        "category": "Soft Shackles",
        "name": "Soft Shackles 3/4 in × 24 in, 2-Pack",
        "short": "Two orange UHMWPE soft shackles with protective sleeves — our go-to connection for winching and recovery.",
        "img": "shackle34",
        "photos": [1, 2, 4, 6],
        "clean_photos": [1],
        "chips": ["66,200 lb breaking strength", "3/4 in × 24 in", "2-pack"],
        "specs": [
            ("Breaking strength", "66,200 lb each"),
            ("Working load limit", "22,000 lb each"),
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
        "photos": [1, 2, 4, 5],
        "clean_photos": [1],
        "chips": ["41,200 lb breaking strength", "1/2 in × 24 in", "2-pack"],
        "specs": [
            ("Breaking strength", "41,200 lb each"),
            ("Working load limit", "13,700 lb each"),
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
        "photos": [1, 2, 6],
        "clean_photos": [1],
        "chips": ["66,200 lb breaking strength", "3/4 in × 24 in", "1 shackle"],
        "specs": [
            ("Breaking strength", "66,200 lb"),
            ("Working load limit", "22,000 lb"),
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
        "title": "Off-Road Recovery Kit with Tree Saver, Shackles & Ring",
        "short": "A winch rigging set in one order, with no heavy steel hardware: anchor strap, connections and a pulley-style aluminum ring.",
        "img": "kit",
        "photos": [1, 4, 5],
        "clean_photos": [1],
        "chips": ["4-piece kit", "Tree saver 36,000 lb", "Ring 66,000 lb"],
        "specs": [
            ("Tree saver", "3.5 in × 8 ft, 36,000 lb breaking strength, WLL 12,000 lb"),
            ("Soft shackles", "2 × 1/2 in × 24 in, 41,200 lb breaking strength, WLL 13,700 lb each"),
            ("Recovery ring", "Aluminum, 66,000 lb breaking strength, WLL 33,000 lb"),
            ("Use with", "Synthetic winch rope only"),
        ],
        "body": [
            "Build a lightweight recovery connection for off-road winching without heavy steel hardware. The kit includes one 3.5 in × 8 ft tree saver strap rated at 36,000 lb breaking strength, two 1/2 in × 24 in soft shackles rated at 41,200 lb breaking strength each, and one aluminum recovery ring rated at 66,000 lb breaking strength.",
            "The wide polyester tree saver helps distribute the load around an approved anchor. The UHMWPE soft shackles provide quick connections without heavy steel hardware, while the recovery ring redirects synthetic winch rope with low friction. Compact components fit easily in a truck, SUV, UTV or ATV recovery bag.",
        ],
        "safety": "Use only with compatible, properly rated recovery points and synthetic winch rope. Never use the recovery ring with steel wire rope. Inspect every component before use and replace any item showing cuts, abrasion, deformation or heat damage. Stay under the working load limit of the lowest-rated part, 12,000 lb.",
        "featured": True,
    },
    {
        "slug": "recovery-ring",
        "asin": "B0G1QBJR2C",
        "category": "Recovery Rings",
        "name": "Recovery Ring for Synthetic Winch Rope",
        "short": "A compact aluminum alternative to a steel snatch block — double your pull or change direction.",
        "img": "ring",
        "photos": [1, 2, 3, 4, 5, 6],
        "clean_photos": [1],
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
        "photos": [1, 10, 11, 5, 6],
        "clean_photos": [1, 10, 11],
        "chips": ["36,000 lb breaking strength", "3.5 in × 8 ft", "Storage bag"],
        "specs": [
            ("Breaking strength", "36,000 lb"),
            ("Working load limit", "12,000 lb"),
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
        "photos": [1, 10, 5, 6, 7, 11],
        "clean_photos": [1, 10, 11],
        "chips": ["36,000 lb breaking strength", "3.5 in × 20 ft", "Storage bag"],
        "specs": [
            ("Breaking strength", "36,000 lb"),
            ("Working load limit", "12,000 lb"),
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

# Comparison table (values from our Amazon A+ comparison modules, 2026-12-14).
COMPARE_ROWS = ["Breaking strength", "Working load limit", "Size", "In the pack", "Material", "Best use"]
COMPARE = {
    "B0FRNKQZBG": ["66,200 lb", "22,000 lb", "3/4 in × 24 in", "2 shackles", "UHMWPE", "Heavy recovery"],
    "B0DWZ85WHQ": ["66,200 lb", "22,000 lb", "3/4 in × 24 in", "1 shackle", "UHMWPE", "Heavy recovery"],
    "B0FRNK2Z4C": ["41,200 lb", "13,700 lb", "1/2 in × 24 in", "2 shackles", "UHMWPE", "Light / medium recovery"],
    "B0G175WGGJ": ["36,000 lb (tree saver, the lowest-rated part)", "12,000 lb (tree saver)", "Tree saver + 2 shackles + ring", "Complete kit", "UHMWPE + polyester + aluminum", "Full winch rigging setup"],
    "B0G1QBJR2C": ["66,000 lb", "33,000 lb", "1 lb, for rope up to 5/8 in", "1 ring", "Billet aluminum", "Redirect the winch line"],
    "B0F56T3QTY": ["36,000 lb", "12,000 lb", "3.5 in × 8 ft", "1 strap", "Polyester", "Tree protection / anchor point"],
    "B0F56MDS22": ["36,000 lb", "12,000 lb", "3.5 in × 20 ft", "1 strap", "Polyester", "Towing & straight-line recovery"],
}

# UPC codes of our products (Amazon SP-API Catalog, Dec 24, 2026). For Google's product data.
GTIN = {
    "B0FRNKQZBG": "199284917439",
    "B0DWZ85WHQ": "198715506518",
    "B0FRNK2Z4C": "199284516373",
    "B0G175WGGJ": "199874640136",
    "B0G1QBJR2C": "199874111360",
    "B0F56T3QTY": "198715460773",
    "B0F56MDS22": "198715749403",
}

# Star rating and number of ratings as Amazon shows them (Seller Central → Voice of the Customer, 2026-12-14).
# Counts are shared inside an Amazon variation family. Shown on the page only — NOT in schema.org markup
# (Google does not allow ratings collected on other sites in review snippets).
RATINGS_DATE = "2026-12-14"
RATINGS = {
    "B0FRNKQZBG": (4.8, 47),
    "B0DWZ85WHQ": (4.8, 47),
    "B0FRNK2Z4C": (4.8, 47),
    "B0G175WGGJ": (4.7, 14),
    "B0G1QBJR2C": (4.9, 22),
    "B0F56T3QTY": (4.8, 76),
    "B0F56MDS22": (4.8, 76),
}


# Questions shown on each product page (our own text; facts from specs above).
QA_SHACKLE = [
    ("How do I close the shackle?", "Pass the rope through the recovery point and the strap loop, open the eye, push the knot through it and pull the eye tight behind the knot. Check that the knot sits fully outside the eye before you load it."),
    ("Where should the sleeve sit?", "Slide the sleeve to the spot where the rope touches metal. It takes the rubbing instead of the load-carrying fiber."),
    ("Can I use it on a sharp D-ring tab?", "No. Sharp or rough edges cut synthetic fiber. Use a smooth, rounded, rated recovery point."),
]
QA = {
    "B0FRNKQZBG": [("3/4 in or 1/2 in: which one do I need?", "The 3/4 in shackle has a 22,000 lb working load limit and suits full-size trucks and loaded SUVs. The 1/2 in shackle has a 13,700 lb working load limit and is easier to fit on small recovery points of UTVs, ATVs and lighter rigs. Check that the rope fits through your recovery point.")] + QA_SHACKLE,
    "B0FRNK2Z4C": [("Is 1/2 in enough for my vehicle?", "Compare the 13,700 lb working load limit with your winch: it should be higher than the pull your winch can make on that connection. For full-size trucks and loaded SUVs we suggest the 3/4 in shackles with a 22,000 lb working load limit.")] + QA_SHACKLE,
    "B0DWZ85WHQ": [("One shackle or the 2-pack?", "Most rigs need two connections: one at the vehicle and one at the anchor or ring. Buy the single as a spare or to replace a worn one; for a first set the 2-pack is the simpler choice.")] + QA_SHACKLE,
    "B0G175WGGJ": [
        ("How do the parts connect?", "Wrap the tree saver low around a healthy tree, join both loops with one soft shackle and run that shackle through the ring. The winch rope goes around the ring's groove and back to your vehicle, where the second shackle connects it to a rated recovery point. With this double line, the tree saver, the shackle at the tree and the ring carry up to twice the winch pull. Keep that load under 12,000 lb, the tree saver's working load limit: about 6,000 lb of pull on the rope."),
        ("What is the kit's weakest part?", "The tree saver, at 36,000 lb breaking strength. Plan every pull around the lowest-rated part of the whole system, including your winch, rope and recovery points."),
        ("Do I need anything else?", "A winch with synthetic rope, gloves, a line damper and rated recovery points on the vehicle. For being pulled out by a second vehicle, add a tow strap. For full-size trucks and loaded SUVs, use 3/4 in shackles (22,000 lb WLL) instead of the 1/2 in pair."),
    ],
    "B0G1QBJR2C": [
        ("How much does a double line help?", "Running the rope through the ring and back to the vehicle roughly doubles the pull on the vehicle and halves the line speed. Friction takes part of the gain."),
        ("Which rope fits?", "Synthetic winch rope up to 5/8 in. Do not use steel cable: it damages the groove."),
        ("Which shackle should I use with it?", "A soft shackle that passes freely through the center hole and is rated for the load. A double line puts up to twice the winch pull on this shackle and on the anchor."),
    ],
    "B0F56T3QTY": [
        ("How do I wrap it?", "Put the strap flat around the trunk, close to the ground, and join both loops with one rated shackle. Do not pull one loop through the other: a choke hitch lowers the strength and can hurt the tree."),
        ("How thick a tree fits?", "The strap is 8 ft long. It suits trunks up to about 20 in across with room left to join the loops; choose a living, well-rooted tree."),
        ("Can I tow with it?", "It is made as an anchor strap. For towing and vehicle-to-vehicle pulls use the 20 ft tow strap."),
    ],
    "B0F56MDS22": [
        ("Tow strap or kinetic rope?", "This is a low-stretch polyester strap for slow, steady pulls. A kinetic rope stretches and is made for a running start. Do not use this strap for jerk or running-start recoveries."),
        ("How do I attach it?", "Use rated recovery points on both vehicles and a rated soft shackle through each loop. Never use a tow ball, bumper or suspension part."),
        ("How do I care for it?", "Rinse off mud and sand, dry it in the shade and store it in the bag. Replace the strap if you see cuts, burns or loose stitching."),
    ],
}

WITH_RING = {"B0G175WGGJ": "Included", "B0F56T3QTY": "With a soft shackle", "B0G1QBJR2C": "—", "B0F56MDS22": "—"}  # shackles: ✓
