"""Makes light .webp copies next to the .jpg photos, and square site icons. Run after adding or replacing a photo.
Needs Pillow:  python3 -m pip install pillow     Run:  python3 _build/make_images.py
Pages use the .webp file when it exists (see build.py); the .jpg stays for link previews in social networks.
"""
import glob
import os
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def webp(src):
    out = src[:-4] + ".webp"
    if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src):
        return 0
    Image.open(src).convert("RGB").save(out, "WEBP", quality=82, method=4)
    if os.path.getsize(out) >= os.path.getsize(src):
        os.remove(out)
        return 0
    return 1


def icons():
    moose = Image.open(ROOT + "/img/brand/moose.png").convert("RGBA")
    side = max(moose.size) + 1
    icon = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    icon.alpha_composite(moose, ((side - moose.width) // 2, (side - moose.height) // 2))
    icon.save(ROOT + "/img/brand/favicon.png", optimize=True)
    icon.save(ROOT + "/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    touch = Image.new("RGBA", (180, 180), (255, 255, 255, 255))  # phones show transparency as black
    small = icon.resize((156, 156), Image.LANCZOS)
    touch.alpha_composite(small, (12, 12))
    touch.convert("RGB").save(ROOT + "/img/brand/apple-touch-icon.png", optimize=True)


if __name__ == "__main__":
    photos = glob.glob(ROOT + "/img/p/*.jpg") + glob.glob(ROOT + "/img/aplus/*/*.jpg") + glob.glob(ROOT + "/img/brand/*.jpg")
    with ThreadPoolExecutor(4) as ex:
        print("new webp files:", sum(ex.map(webp, photos)))
    icons()
