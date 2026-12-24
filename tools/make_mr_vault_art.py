# -*- coding: utf-8 -*-
"""Draw the few flat pictures the Resource Vault's later designs need and CA has no file for: the supply
state's dot, and the fill of the food bar and of a store's bar, one per colour, since no call tints a picture at runtime.

    py tools/make_mr_vault_art.py            # writes Modding Files/pack/ui/derpy_mr/*.png
    py tools/make_mr_vault_art.py --check    # exit 1 when a shipped file is not what this draws
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL = "ui/derpy_mr/"
OUT = os.path.join(ROOT, "Modding Files", "pack", *REL.strip("/").split("/"))
# CA's own, out of db/ui_colours_tables: alliance_ally, green, orange, red
INK = {"home": (0x68, 0xCE, 0xFF), "good": (0xA0, 0xFF, 0x37), "low": (0xFF, 0xAD, 0x5B), "bad": (0xFF, 0x2D, 0x2D),
       "stock": (0xE6, 0xE1, 0xD6)}
PATHS = tuple(REL + "%s_%s.png" % (kind, ink) for kind in ("dot", "fill") for ink in INK if (kind, ink) != ("dot", "stock"))


def dot(rgb):
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 123, 123), fill=(0, 0, 0, 255))
    d.ellipse((18, 18, 109, 109), fill=tuple(v * 85 // 100 for v in rgb) + (255,))
    return im.resize((16, 16), Image.LANCZOS)


def fill(rgb):
    """Lit along its top edge, darker below, as CA's own bars are."""
    from PIL import Image
    im = Image.new("RGBA", (8, 8))
    for y in range(8):
        k = (95, 85, 74, 66, 60, 54, 48, 42)[y]
        im.paste(tuple(v * k // 100 for v in rgb) + (255,), (0, y, 8, y + 1))
    return im


def main(argv):
    from PIL import Image, ImageChops
    os.makedirs(OUT, exist_ok=True)
    stale = []
    for rel in PATHS:
        kind, ink = os.path.basename(rel)[:-len(".png")].split("_")
        im, path = {"dot": dot, "fill": fill}[kind](INK[ink]), os.path.join(OUT, os.path.basename(rel))
        if "--check" not in argv:
            im.save(path, optimize=True)
        elif not os.path.isfile(path) or ImageChops.difference(Image.open(path).convert("RGBA"), im).getbbox():
            stale.append(os.path.basename(path))
    stale += sorted(set(os.listdir(OUT)) - {os.path.basename(p) for p in PATHS})
    print("vault art: %d pictures, wrong or not drawn here: %s" % (len(PATHS), stale or "none"))
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
