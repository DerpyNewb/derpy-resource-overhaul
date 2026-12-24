# -*- coding: utf-8 -*-
"""Read CA's .cuf bitmap fonts and draw text in them with the game shut, by font category.

    py tools/read_cuf.py header_24_bold "Resource Vault" out.png
    py tools/read_cuf.py --selftest

A .cuf: "CUF0", eleven u16 (the second is the line height), u16 glyph count, u32 bitmap size, u16[65536]
code -> glyph (0xFFFF none), five bytes a glyph (top, x offset as i8, width, height, advance), u32 a glyph
into the bitmap, 8-bit coverage, then u16 n, u16 first code and an n x n byte table: the pair advance.
ui/fontcategories.xml (ui3.pack) says which font and size each fontcat_name draws.
"""
import functools
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
DATA = r"F:\SteamLibrary\steamapps\common\Total War WARHAMMER III\data"
CACHE = os.path.join(ROOT, ".skilltree_cache", "ui_preview", "font")


def _fetch(pack, path):
    """A game file's bytes, cached beside the preview's art."""
    dest = os.path.join(CACHE, os.path.basename(path))
    if not os.path.isfile(dest):
        from read_pack_index import read
        from read_vanilla_loc import _decompress
        os.makedirs(CACHE, exist_ok=True)
        got = [(c, b) for p, c, b in read(os.path.join(DATA, pack), path) if p.replace("\\", "/") == path]
        if not got:
            raise KeyError("%s is not in %s" % (path, pack))
        with open(dest, "wb") as fh:
            fh.write(_decompress(got[0][1]) if got[0][0] else got[0][1])
    with open(dest, "rb") as fh:
        return fh.read()


class Cuf(object):
    def __init__(self, data):
        assert data[:4] == b"CUF0", data[:4]
        head = struct.unpack_from("<12H", data, 4)
        self.line, n = head[1], head[11]
        size = struct.unpack_from("<I", data, 28)[0]
        self.map = struct.unpack_from("<65536H", data, 32)
        at = 32 + 131072
        self.glyphs = [struct.unpack_from("<bbBBB", data, at + i * 5) for i in range(n)]
        self.at = struct.unpack_from("<%dI" % n, data, at + n * 5)
        self.bits = data[at + n * 9:at + n * 9 + size]
        tail = at + n * 9 + size
        self.pn, self.p0 = struct.unpack_from("<2H", data, tail)
        self.pairs = data[tail + 4:tail + 4 + self.pn * self.pn]

    def _advance(self, a, b):
        i, j = ord(a) - self.p0, ord(b) - self.p0
        if 0 <= i < self.pn and 0 <= j < self.pn:
            return self.pairs[i * self.pn + j]
        return self.glyphs[self.map[ord(a)]][4]

    def _clean(self, text):
        return "".join(c if ord(c) < 65536 and self.map[ord(c)] != 0xFFFF else "?" for c in text)

    def width(self, text):
        text = self._clean(text)
        return sum(self._advance(a, b) for a, b in zip(text, text[1:] + " ")) if text else 0

    def draw(self, image, xy, text, fill):
        """`text` on an RGBA image, its line box's top left at xy."""
        from PIL import Image
        text = self._clean(text)
        x, y = int(round(xy[0])), int(round(xy[1]))
        for a, b in zip(text, text[1:] + " "):
            g = self.map[ord(a)]
            top, left, w, h, _adv = self.glyphs[g]
            if a != " ":
                mask = Image.frombytes("L", (w, h), self.bits[self.at[g]:self.at[g] + w * h])
                if fill[3] < 255:
                    mask = mask.point(lambda v: v * fill[3] // 255)
                ink = Image.new("RGBA", (w, h), tuple(fill[:3]) + (255,))
                ink.putalpha(mask)
                px, py = x + left, y + top
                if px >= 0 and py >= 0:
                    image.alpha_composite(ink, (px, py))
            x += self._advance(a, b)


@functools.lru_cache(None)
def categories():
    """{fontcat_name: (font, size)} out of ui/fontcategories.xml."""
    text = _fetch("ui3.pack", "ui/fontcategories.xml").decode("utf-8")
    return {m.group(1): (m.group(2).lower(), int(m.group(3)))
            for m in re.finditer(r'<font\s+name="([^"]+)"\s+font_name="([^"]+)"\s+size="(\d+)"', text)}


@functools.lru_cache(None)
def font(category):
    name, size = categories()[category]
    return Cuf(_fetch("local_en.pack", "font/%s_%d.cuf" % (name, size)))


def selftest():
    f = font("body_12")
    assert categories()["header_24_bold"] == ("la_gioconda_uppercase", 24)
    assert f.width("") == 0 and f.width("iiii") < f.width("WWWW")
    for ch in "Wg.1":
        g = f.map[ord(ch)]
        assert f.glyphs[g][2] * f.glyphs[g][3] == f.at[g + 1] - f.at[g], ch
    assert f.width("AV") < f.glyphs[f.map[65]][4] + f.glyphs[f.map[86]][4], "no kerning read"
    from PIL import Image
    im = Image.new("RGBA", (200, 40))
    f.draw(im, (5, 5), "Vault \u4e2d", (255, 255, 255, 255))
    box = im.getbbox()
    assert box and abs(box[2] - 5 - f.width("Vault ?")) <= 3, box
    print("read_cuf selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        from PIL import Image
        f = font(sys.argv[1])
        im = Image.new("RGBA", (f.width(sys.argv[2]) + 20, f.line + 20), (32, 26, 20, 255))
        f.draw(im, (10, 10), sys.argv[2], (255, 248, 215, 255))
        im.save(sys.argv[3])
