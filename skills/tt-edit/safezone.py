#!/usr/bin/env python3
"""safezone.py - check that on-screen text, faces and prices stay clear of TikTok's UI.

TikTok publishes NO official pixel spec, and the UI shifts with device, caption length and placement.
These zones are a conservative composite of commonly cited creator/agency overlays for a 1080x1920 frame:

  top bar          y < 150      (Following/For You tabs, LIVE, search)
  bottom stack     y > 1500     (username, caption, sound, Shop anchor; grows with long captions)
  right rail       x > 930 and 650 < y < 1650   (avatar, like, comment, save, share, sound disc)
  edges            x < 60 or x > 1020           (side crop on tall phones)
  shop/ads extra   y > 1380 when --shop          (product anchor + CTA button sit higher)

    python3 safezone.py --box "hook:90,260,900,220" --box "price:700,1450,300,120"
    python3 safezone.py boxes.json [--shop] [--svg overlay.svg]
    python3 safezone.py --svg overlay.svg                  # blank 1080x1920 guide to drop on your editor timeline

Boxes: name:x,y,w,h in pixels of a 1080x1920 frame (or 0-1 fractions). boxes.json = [{"name","x","y","w","h"}].
"""
import json, os, re, sys

W, H = 1080, 1920
def zones(shop):
    z = [("top bar", 0, 0, W, 150), ("bottom stack", 0, 1500, W, H - 1500), ("right rail", 930, 650, W - 930, 1000),
         ("left edge", 0, 0, 60, H), ("right edge", 1020, 0, 60, H)]
    if shop: z.append(("shop anchor/CTA", 0, 1380, W, 120))
    return z

def overlap(a, b):
    ax, ay, aw, ah = a; bx, by, bw, bh = b
    ix = max(0, min(ax + aw, bx + bw) - max(ax, bx)); iy = max(0, min(ay + ah, by + bh) - max(ay, by))
    return ix * iy

def parse_box(s):
    name, _, nums = s.partition(":")
    v = [float(x) for x in re.split(r"[,\s]+", nums.strip())]
    if all(x <= 1 for x in v): v = [v[0] * W, v[1] * H, v[2] * W, v[3] * H]
    return {"name": name or "box", "x": v[0], "y": v[1], "w": v[2], "h": v[3]}

def svg(path, shop, boxes):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
    for n, x, y, w, h in zones(shop):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ff2d55" fill-opacity="0.28"/>')
        parts.append(f'<text x="{x + 12}" y="{y + 34}" font-family="sans-serif" font-size="26" fill="#fff">{n}</text>')
    parts.append(f'<rect x="60" y="150" width="870" height="1350" fill="none" stroke="#25f4ee" stroke-width="4" stroke-dasharray="18 10"/>')
    parts.append('<text x="74" y="190" font-family="sans-serif" font-size="28" fill="#25f4ee">SAFE: text, face, price, CTA</text>')
    for b in boxes:
        parts.append(f'<rect x="{b["x"]}" y="{b["y"]}" width="{b["w"]}" height="{b["h"]}" fill="none" stroke="#ffe600" stroke-width="5"/>')
        parts.append(f'<text x="{b["x"] + 8}" y="{b["y"] + 30}" font-family="sans-serif" font-size="26" fill="#ffe600">{b["name"]}</text>')
    parts.append("</svg>")
    open(path, "w").write("\n".join(parts))

def main():
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    shop = "--shop" in a; a = [x for x in a if x != "--shop"]
    out_svg = None; boxes = []
    while "--svg" in a:
        i = a.index("--svg"); out_svg = a[i + 1]; del a[i:i + 2]
    while "--box" in a:
        i = a.index("--box"); boxes.append(parse_box(a[i + 1])); del a[i:i + 2]
    if a and os.path.exists(a[0]): boxes += json.load(open(a[0]))
    bad = 0
    for b in boxes:
        r = (b["x"], b["y"], b["w"], b["h"]); area = b["w"] * b["h"] or 1
        hits = [(n, overlap(r, (x, y, w, h)) / area) for n, x, y, w, h in zones(shop)]
        hits = [(n, f) for n, f in hits if f > 0.02]
        if hits:
            bad += 1
            print(f"  FAIL  {b['name']:<14} covered by " + ", ".join(f"{n} ({f:.0%})" for n, f in hits))
            cx = min(max(b["x"], 60), 930 - b["w"]) if b["w"] < 870 else 60
            cy = min(max(b["y"], 150), (1380 if shop else 1500) - b["h"])
            print(f"        move to ~ x={int(cx)}, y={int(cy)} (keep inside x 60-930, y 150-{1380 if shop else 1500})")
        else:
            print(f"  ok    {b['name']}")
    if out_svg:
        svg(out_svg, shop, boxes); print(f"  wrote overlay guide -> {out_svg} (import as a top layer, hide before export)")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
