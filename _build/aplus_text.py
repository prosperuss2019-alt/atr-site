"""Site wording for the blocks taken from Amazon A+ (aplus.json).

The Amazon texts are kept as they are in aplus.json; here we replace claims that a
visitor or an ad reviewer could not verify, and drop photos that contradict our safety notes.
"""

SHACKLE_BANNER = {
    "headline": "Lighter Than Steel. Rated in Pounds.",
    "text": "ATR soft shackles are made from UHMWPE synthetic fiber. They weigh far less than a steel D-ring, do not rust, and fold into a small bag. Breaking strength and working load limit are listed for every size.",
}
FEATURES = {
    "Reinforced Protective Sleeve": "The cover takes dirt and rubbing instead of the load-carrying fiber. Slide it to the point of contact.",
    "UHMWPE Fiber Core": "High-strength synthetic fiber with little stretch and much lower weight than steel.",
    "Secure Knot Construction": "The tied knot locks behind the eye under load and opens by hand once tension is off.",
    "Reinforced Loops": "Extra stitching and a protective cover help reduce wear where the strap meets the shackle.",
    "Wide Webbing": "The 3.5 in width spreads the load over a larger area.",
    "Rubber Logo Patch": "A rubber patch makes the strap easy to find in a bag or on the trail.",
    "Ring Setup": "Used with a recovery ring to change the pull direction. Run as a double line, it reduces the load on the winch but raises the load on the anchor.",
    "Heavy Duty Towing": "Steady, controlled towing between rated points on two vehicles.",
}
BANNERS = {
    "kit": {"headline": "One Set, Made to Work Together", "text": "The tree saver protects the anchor and spreads the load, the soft shackles join the parts without steel hardware, and the ring redirects the winch rope."},
    "ring": {"headline": "Change Direction or Double the Pull", "text": "The winch rope runs in the ring's smooth groove, held by a soft shackle. It does the job of a snatch block without its weight. For synthetic rope only."},
    "strap36": {"text": "Low-stretch polyester webbing, 3.5 in wide, with reinforced loops and heavy stitching. Made for slow, steady pulls and straight-line towing."},
    "treesaver": {"headline": "A Wide, Rated Anchor Point", "text": "Wraps flat around the trunk, spreads the load over 3.5 in of webbing and keeps the winch rope off the bark."},
}
DROP_CARDS = {"Kinetic Recovery Setup", "Load Distribution Setup"}  # contradict the safety text
RING_PHOTO = {"src": "/img/aplus/treesaver/m6-c2.jpg", "alt": "Recovery ring held by a black soft shackle on a tree saver strap, red winch rope in the groove", "w": 900, "h": 675}
TEAM_ALT = "Off-road drivers in ATR shirts with their trucks in the California desert"
ALTS = {  # Amazon descriptions that did not match the photo
    "treesaver/m2-d": "Orange ATR tree saver strap wrapped around a tree trunk",
    "treesaver/m3-d": "Orange ATR tree saver strap with black sleeves on the loops and a yellow ATR patch",
    "strap36/m2-d": "Orange ATR tow strap connected to the rear tow hook of an SUV with a soft shackle",
    "strap36/m3-d": "Orange ATR tow strap with black sleeves on the loops and a yellow ATR patch",
    "strap36/m6-c1": "ATR tow strap attached to a black pickup stuck in desert sand",
    "strap36/m6-c2": "White box truck connected to another truck with an orange ATR tow strap",
}


def fix_alts(node):
    if isinstance(node, dict):
        if "src" in node:
            node["alt"] = ALTS.get(node["src"][len("/img/aplus/"):-len(".jpg")], node["alt"])
        node = list(node.values())
    if isinstance(node, list):
        for x in node:
            fix_alts(x)


def clean(aplus):
    fix_alts(aplus)
    for key, modules in aplus.items():
        photo = next((m["image"] for m in modules if m["type"] == "features" and m.get("image")), None)
        for m in modules:
            if m["type"] == "banner":
                if m.get("headline") or m.get("text"):
                    m.update(SHACKLE_BANNER if key.startswith("shackle") else BANNERS.get(key, {}))
                    if key == "ring":  # the old photo does not show where the shackle is attached
                        m["desktop"], m["mobile"] = dict(RING_PHOTO), None
                    if key in ("shackle34", "shackle1") and photo:
                        m["desktop"], m["mobile"] = photo, None
                elif m.get("desktop"):
                    m["desktop"]["alt"] = TEAM_ALT
            for it in m.get("items", []):
                if m["type"] in ("features", "columns") and it.get("title") in FEATURES:
                    it["text"] = FEATURES[it["title"]]
            if m["type"] == "columns":
                m["items"] = [i for i in m["items"] if i["title"] not in DROP_CARDS]
            if m["type"] == "features" and key in ("shackle34", "shackle1"):
                m["image"] = None  # this photo is now the banner
    return aplus
