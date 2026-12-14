"""Turns raw Amazon A+ documents (saved from SP-API A+ Content API) into _build/aplus.json
and downloads the images to img/aplus/<key>/.

Raw JSON lives in the private Amazon project: Amazon/.business/assets/aplus-<date>/<key>.json
Run: python3 _build/aplus_extract.py [raw_dir]
"""

import json
import os
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = (
    sys.argv[1]
    if len(sys.argv) > 1
    else os.path.join(
        os.path.dirname(ROOT), "Amazon", ".business", "assets", "aplus-2026-12-14"
    )
)
CDN = "https://m.media-amazon.com/images/S/"
CACHE = os.path.join(os.environ.get("TMPDIR", "/tmp"), "atr-aplus-cache")
os.makedirs(CACHE, exist_ok=True)


def val(o):
    if not o:
        return ""
    if "textList" in o:
        return "\n".join(t.get("value", "") for t in o["textList"]).strip()
    return (o.get("value") or "").strip()


def fetch_image(img, key, name, max_px):
    """Download an A+ image and save a resized JPEG. Returns site path or None."""
    if not img or not img.get("uploadDestinationId"):
        return None
    uid = img["uploadDestinationId"]
    cached = os.path.join(CACHE, uid.split("/")[-1])
    if not os.path.exists(cached):
        tries = (
            [uid] if "." in uid.split("/")[-1] else [uid + ".jpg", uid + ".png", uid]
        )
        for t in tries:
            try:
                urllib.request.urlretrieve(CDN + t, cached)
                break
            except Exception:
                continue
        else:
            return None
    out_dir = os.path.join(ROOT, "img", "aplus", key)
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, name + ".jpg")
    subprocess.run(
        [
            "sips",
            "-s",
            "format",
            "jpeg",
            "-s",
            "formatOptions",
            "78",
            "-Z",
            str(max_px),
            cached,
            "--out",
            out,
        ],
        capture_output=True,
    )
    if not os.path.exists(out):
        return None
    dims = subprocess.run(
        ["sips", "-g", "pixelWidth", "-g", "pixelHeight", out],
        capture_output=True,
        text=True,
    ).stdout.split()
    w, h = int(dims[-3]), int(dims[-1])
    return {
        "src": f"/img/aplus/{key}/{name}.jpg",
        "alt": (img.get("altText") or "").strip(),
        "w": w,
        "h": h,
    }


def body_of(m):
    return next(v for k, v in m.items() if k != "contentModuleType" and v)


def extract(key, doc):
    out = []
    for i, m in enumerate(
        doc["contentRecord"]["contentDocument"]["contentModuleList"], 1
    ):
        t = m["contentModuleType"]
        b = body_of(m)
        p = f"m{i}"
        if t in ("PREMIUM_FULL_BACKGROUND_TEXT", "PREMIUM_FULL_BACKGROUND_IMAGE"):
            out.append(
                {
                    "type": "banner",
                    "sub": val(b.get("subheadline")),
                    "headline": val(b.get("headline")),
                    "text": val(b.get("description")),
                    "position": b.get("positionType", "LEFT"),
                    "desktop": fetch_image(b.get("desktopImage"), key, p + "-d", 1600),
                    "mobile": fetch_image(b.get("mobileImage"), key, p + "-m", 900),
                }
            )
        elif t == "PREMIUM_HOTSPOT_IMAGE":
            feats = []
            for j, h in enumerate(b.get("hotSpots", []), 1):
                hs = h.get("imageHotSpot", h)
                feats.append(
                    {
                        "title": val(hs.get("title")),
                        "text": val(hs.get("description")),
                        "img": fetch_image(
                            hs.get("mobileImage"), key, f"{p}-f{j}", 900
                        ),
                    }
                )
            out.append(
                {
                    "type": "features",
                    "image": fetch_image(b.get("desktopImage"), key, p + "-d", 1600),
                    "items": feats,
                }
            )
        elif t in (
            "PREMIUM_FOUR_COLUMN_IMAGES",
            "PREMIUM_DUAL_IMAGE_TEXT",
            "PREMIUM_THREE_IMAGE_TEXT",
        ):
            cols = []
            for j, c in enumerate(b.get("columns", []), 1):
                ic = c.get("imageColumn", c)
                cols.append(
                    {
                        "title": val(ic.get("headline")),
                        "text": val(ic.get("description")),
                        "img": fetch_image(ic.get("image"), key, f"{p}-c{j}", 900),
                    }
                )
            out.append(
                {"type": "columns", "headline": val(b.get("headline")), "items": cols}
            )
        elif t == "PREMIUM_COMPARISON_SCROLLER":
            prods = []
            for c in b.get("comparisonProducts", []):
                cp = c.get("comparisonProduct", c)
                prods.append(
                    {
                        "asin": val(cp.get("productAsin")),
                        "title": val(cp.get("productTitle")),
                    }
                )
            rows = []
            for r in b.get("comparisonRows", []):
                cr = r.get("comparisonRow", r)
                kind = val(cr.get("comparisonType"))
                cells = [
                    str(f.get("comparisonField", f).get("value", "")).strip()
                    for f in cr.get("comparisonFields", [])
                ]
                rows.append(
                    {"name": val(cr.get("metricName")), "kind": kind, "cells": cells}
                )
            out.append(
                {
                    "type": "compare",
                    "headline": val(b.get("headline")),
                    "products": prods,
                    "rows": rows,
                }
            )
        elif t == "BRAND_STORY_IMAGE_WITH_LOGO":
            out.append(
                {
                    "type": "brand_banner",
                    "desktop": fetch_image(
                        b.get("backgroundImage") or b.get("desktopImage"),
                        key,
                        p + "-d",
                        1600,
                    ),
                }
            )
        elif t == "BRAND_STORY_ABOUT":
            out.append(
                {
                    "type": "brand_about",
                    "headline": val(b.get("headline")),
                    "text": val(b.get("description") or b.get("body")),
                    "img": fetch_image(b.get("image"), key, p, 900),
                }
            )
        elif t == "BRAND_STORY_MEDIA_ASSET":
            out.append(
                {
                    "type": "brand_media",
                    "headline": val(b.get("headline")),
                    "text": val(b.get("description") or b.get("body")),
                    "img": fetch_image(
                        b.get("image") or b.get("mediaAsset"), key, p, 900
                    ),
                }
            )
        elif t == "BRAND_STORY_QUESTIONS":
            qs = []
            for q in b.get("questions", []) or b.get("questionAnswers", []):
                qq = q.get("question", q)
                qs.append(
                    {
                        "q": val(qq.get("question") if isinstance(qq, dict) else None)
                        or val(q.get("headline")),
                        "a": val(qq.get("answer") if isinstance(qq, dict) else None)
                        or val(q.get("body")),
                    }
                )
            out.append({"type": "brand_faq", "items": qs, "raw_keys": list(b.keys())})
        else:
            out.append({"type": "skip", "module": t})
    return out


if __name__ == "__main__":
    result = {}
    for fn in sorted(os.listdir(RAW)):
        if fn.endswith(".json"):
            key = fn[:-5]
            result[key] = extract(key, json.load(open(os.path.join(RAW, fn))))
            print(key, [m["type"] for m in result[key]])
    json.dump(
        result,
        open(os.path.join(HERE, "aplus.json"), "w"),
        ensure_ascii=False,
        indent=1,
    )
