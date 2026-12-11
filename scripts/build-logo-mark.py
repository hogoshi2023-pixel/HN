# -*- coding: utf-8 -*-
"""Cut the HONG NGUYEN HN monogram out of a photo of the factory sign.

The source is an opaque photo (light blue gradient wall behind the mark), so
the background has to be removed.  A per-row background estimate is used and
each pixel is alpha-matted against it:

    a = ((obs - bg) . (mark - bg)) / |mark - bg|^2

Two mark cores are used (red H, navy N); the one with the smaller residual
wins, and the pixel colour is un-mixed so the edge keeps no blue halo.

Usage:  python scripts/build-logo-mark.py <source.png> [out.png]
"""
import os
import sys

from PIL import Image

RED = (204, 0, 31)
NAVY = (4, 37, 85)

# a pixel is "background" when it is bright and only weakly tinted
BG_MIN = (196, 214, 236)


def bg_colour(rgb, rows_bg):
    """Background colour for a pixel: per-row median of the light pixels."""
    r, g, b = rgb
    if r >= BG_MIN[0] and g >= BG_MIN[1] and b >= BG_MIN[2]:
        return rows_bg
    return None


def build(src, out):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    px = im.load()

    # ---- per-row background estimate -------------------------------------
    rows_bg = []
    for y in range(h):
        light = []
        for x in range(w):
            r, g, b = px[x, y]
            if r >= BG_MIN[0] and g >= BG_MIN[1] and b >= BG_MIN[2]:
                light.append((r, g, b))
        if light:
            light.sort()
            mid = len(light) // 2
            rows_bg.append(light[mid])
        else:
            rows_bg.append(rows_bg[-1] if rows_bg else (244, 244, 244))

    # ---- alpha matte ------------------------------------------------------
    out_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    op = out_img.load()
    for y in range(h):
        bg = rows_bg[y]
        for x in range(w):
            obs = px[x, y]
            best = None
            for core in (RED, NAVY):
                d = [core[i] - bg[i] for i in range(3)]
                denom = sum(v * v for v in d)
                if denom == 0:
                    continue
                a = sum((obs[i] - bg[i]) * d[i] for i in range(3)) / denom
                resid = sum((obs[i] - (bg[i] + a * d[i])) ** 2 for i in range(3))
                if best is None or resid < best[1]:
                    best = (a, resid, core, d, denom)
            a, _resid, core, d, denom = best
            if a <= 0.06:
                continue
            if a > 1.0:
                a = 1.0
            # un-mix the colour so the edge carries no background tint
            col = []
            for i in range(3):
                c = (obs[i] - (1 - a) * bg[i]) / a
                col.append(max(0, min(255, int(round(c)))))
            op[x, y] = (col[0], col[1], col[2], int(round(a * 255)))

    # ---- crop to the mark --------------------------------------------------
    bbox = out_img.getbbox()
    if bbox:
        out_img = out_img.crop(bbox)
    # small transparent margin so the mark does not touch the box edge
    pad = 2
    canvas = Image.new("RGBA", (out_img.width + pad * 2, out_img.height + pad * 2),
                        (0, 0, 0, 0))
    canvas.paste(out_img, (pad, pad), out_img)
    out_img = canvas

    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    out_img.save(out)
    print("wrote %s  %dx%d  %d bytes" % (out, out_img.width, out_img.height,
                                         os.path.getsize(out)))
    return out_img


if __name__ == "__main__":
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "public/images/logo-hn.png"
    build(src, out)
