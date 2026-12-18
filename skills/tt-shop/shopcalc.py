#!/usr/bin/env python3
"""shopcalc.py - TikTok Shop / affiliate math, so decisions run on GPM and real commission, not on views.

    python3 shopcalc.py video --views 48000 --orders 132 --gmv 9850000 --commission 12
    python3 shopcalc.py batch videos.csv            # columns: title,views,orders,gmv[,commission][,returns]
    python3 shopcalc.py target --gmv-goal 50000000 --gpm 180000 --commission 10
    python3 shopcalc.py live --viewers 3200 --avg-watch-s 75 --orders 61 --gmv 7400000 --minutes 120

Definitions (TikTok Shop's own vocabulary):
  GPM   = GMV per 1,000 views  (the number that tells you if a video SELLS, independent of reach)
  CVR   = orders / views       (video)   or orders / viewers (LIVE)
  AOV   = GMV / orders
  commission earned = GMV x commission% x (1 - return rate)   - commission is paid on completed, non-returned orders
Currency is whatever you feed in (Rp by default in the printout). Nothing is estimated if not supplied.
"""
import csv, json, sys

def rp(x): return "-" if x is None else f"Rp {x:,.0f}".replace(",", ".")

def metrics(views, orders, gmv, commission=None, returns=0.0):
    m = {"views": views, "orders": orders, "gmv": gmv}
    m["gpm"] = gmv / views * 1000 if views else None
    m["cvr_pct"] = orders / views * 100 if views else None
    m["aov"] = gmv / orders if orders else None
    m["commission_earned"] = gmv * commission / 100 * (1 - returns / 100) if commission is not None else None
    return m

def opt(a, n, d=None, t=float):
    if n in a:
        i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return t(v)
    return d

def main():
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    mode = a.pop(0); as_json = "--json" in a
    if mode == "video":
        m = metrics(opt(a, "--views"), opt(a, "--orders"), opt(a, "--gmv"), opt(a, "--commission"), opt(a, "--returns", 0.0))
        if as_json: print(json.dumps(m, indent=1)); return
        print(f"  GPM {rp(m['gpm'])} per 1k views | CVR {m['cvr_pct']:.3f}% | AOV {rp(m['aov'])} | commission {rp(m['commission_earned'])}")
    elif mode == "batch":
        rows = list(csv.DictReader(open(a[0], encoding="utf-8-sig")))
        out = []
        for r in rows:
            f = lambda k: float(str(r.get(k) or 0).replace(".", "").replace(",", ".")) if r.get(k) not in (None, "") else None
            out.append(dict(title=r.get("title", ""), **metrics(f("views") or 0, f("orders") or 0, f("gmv") or 0, f("commission"), f("returns") or 0)))
        out.sort(key=lambda m: -(m["gpm"] or 0))
        if as_json: print(json.dumps(out, indent=1, ensure_ascii=False)); return
        print(f"\n  {'GPM':>14} {'CVR%':>7} {'views':>10} {'orders':>7}  title   (sorted by GPM: what SELLS, not what's seen)")
        for m in out:
            print(f"  {rp(m['gpm']):>14} {m['cvr_pct'] or 0:>7.3f} {m['views']:>10,.0f} {m['orders']:>7,.0f}  {m['title'][:50]}")
        hv = max(out, key=lambda m: m["views"]); hg = out[0]
        if hv is not hg:
            print(f"\n  Most-viewed ('{hv['title'][:30]}') is NOT the best seller ('{hg['title'][:30]}'). Re-shoot the seller's hook/demo with the viewed one's topic.")
    elif mode == "target":
        goal, gpm, com = opt(a, "--gmv-goal"), opt(a, "--gpm"), opt(a, "--commission")
        views = goal / gpm * 1000
        print(f"  To reach {rp(goal)} GMV at GPM {rp(gpm)} you need ~{views:,.0f} views" + (f", earning ~{rp(goal * com / 100)} before returns" if com else ""))
        print("  Lever check: +20% GPM (better hook/demo/price-in-3s) saves the same as +20% views - and is usually cheaper.")
    elif mode == "live":
        v, w, o, g, mins = opt(a, "--viewers"), opt(a, "--avg-watch-s"), opt(a, "--orders"), opt(a, "--gmv"), opt(a, "--minutes")
        print(f"  CVR {o / v * 100:.2f}% | AOV {rp(g / o if o else None)} | GMV/hour {rp(g / mins * 60 if mins else None)} | GPM {rp(g / v * 1000)} per 1k viewers | avg watch {w:.0f}s")
        if w and w < 60: print("  avg watch under 60s: the room is a doorway - tighten the 3-minute script loop and re-hook every pitch")
    else:
        print(__doc__)

if __name__ == "__main__":
    main()
