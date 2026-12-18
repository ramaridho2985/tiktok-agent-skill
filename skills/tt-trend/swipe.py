#!/usr/bin/env python3
"""swipe.py - find what is ACTUALLY working in a niche, not what big accounts post.

Raw views rank account size. This ranks each video by how far it beat ITS OWN CREATOR's median
(the outlier multiple), then cross-checks the quality signals TikTok weighs heavily: share rate and
save rate (shares/views, saves/views), which are far harder to fake than likes.

    python3 swipe.py data.json                    # data.json = output of fetch.py (any mode) or normalize
    python3 swipe.py data.json --min 2.0 --top 15
    python3 swipe.py data.json --mode set         # tag/search lists with few videos per creator
    python3 swipe.py data.json --json

Modes:
  creator (default)  multiple = views / median(views of same creator). Needs >= 4 videos per creator;
                     creators with fewer are skipped and listed.
  set                multiple = views / median(views of the whole set). Use for hashtag/search pulls.
Both modes print share-rate and save-rate percentiles inside the set so a "viral" video carried by
one lucky push (high views, low shares) is visible as such.

The formula label is a judgement about the CAPTION wording (matched against tt-script/hooks.json),
not a claim about why the video got its views. Say that when presenting it.
"""
import json, os, re, statistics, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))

def find_asset(name):
    for d in (HERE, os.path.join(HERE, "..", "tt-script"), os.path.join(HERE, "..", "scripts")):
        p = os.path.join(d, name)
        if os.path.exists(p): return p
    return None

_h = find_asset("hooks.json")
FORMULAS = json.load(open(_h, encoding="utf-8"))["hooks"] if _h else []

def classify(t):
    best, hits = "Unclassified", 0
    for f in FORMULAS:
        n = sum(1 for p in f["match"] if re.search(p, t or "", re.I))
        if n > hits: best, hits = f["name"], n
    return best

def pct_rank(vals, v):
    vals = sorted(x for x in vals if x is not None)
    if v is None or not vals: return None
    return round(100 * sum(1 for x in vals if x <= v) / len(vals))

def bucket(sec):
    if sec is None: return "unknown"
    for lim, name in ((15, "<15s"), (30, "15-30s"), (60, "30-60s"), (90, "60-90s"), (180, "90-180s")):
        if sec < lim: return name
    return "180s+"

def main():
    a = sys.argv[1:]
    if not a or not os.path.exists(a[0]):
        print(__doc__); sys.exit(0)
    def opt(n, d):
        return type(d)(a[a.index(n) + 1]) if n in a else d
    mn, top, mode = opt("--min", 2.0), opt("--top", 10), opt("--mode", "creator")
    data = json.load(open(a[0], encoding="utf-8"))
    if isinstance(data, dict): data = [data]
    data = [d for d in data if d.get("views")]
    if not data: sys.exit("no records with view counts")

    skipped, rows = [], []
    if mode == "set":
        med = statistics.median(d["views"] for d in data)
        for d in data: rows.append(dict(d, multiple=round(d["views"] / med, 2), baseline=int(med)))
    else:
        by = {}
        for d in data: by.setdefault(d.get("creator") or "?", []).append(d)
        for c, vids in by.items():
            if len(vids) < 4:
                skipped.append(f"{c} ({len(vids)})"); continue
            med = statistics.median(v["views"] for v in vids)
            for v in vids: rows.append(dict(v, multiple=round(v["views"] / med, 2) if med else 0, baseline=int(med)))
        if not rows:
            sys.exit("no creator had >= 4 videos. Re-run with --mode set, or fetch more per profile (fetch.py profile --limit 30).")

    shares = [r.get("share_rate") for r in rows]; saves = [r.get("save_rate") for r in rows]
    for r in rows:
        r["share_pct"] = pct_rank(shares, r.get("share_rate"))
        r["save_pct"] = pct_rank(saves, r.get("save_rate"))
        r["formula"] = classify(r.get("caption"))
        q = [x for x in (r["share_pct"], r["save_pct"]) if x is not None]
        r["quality"] = "deep" if q and min(q) >= 70 else "shallow" if q and max(q) < 40 else "mixed" if q else "n/a"
    hits = sorted([r for r in rows if r["multiple"] >= mn], key=lambda r: -r["multiple"])[:top]

    if "--json" in a:
        print(json.dumps({"outliers": hits, "skipped_creators": skipped}, indent=1, ensure_ascii=False)); return

    print(f"\n  {len(rows)} videos scored ({mode} mode), {len(hits)} at >= {mn}x\n")
    for i, r in enumerate(hits, 1):
        cap = (r.get("caption") or "").replace("\n", " ")[:90]
        print(f"  {i:>2}. {r['multiple']:>5}x  {r.get('views'):>11,} views  (baseline {r['baseline']:,})  @{r.get('creator')}")
        print(f"      {cap}")
        print(f"      share {r.get('share_rate')}% (p{r['share_pct']})  save {r.get('save_rate')}% (p{r['save_pct']})  "
              f"quality={r['quality']}  len={bucket(r.get('duration'))}  formula={r['formula']}")
        print(f"      {r.get('url')}\n")
    if hits:
        print("  PATTERNS IN THE OUTLIERS (vs whole set)")
        lb, la = Counter(bucket(r.get("duration")) for r in hits), Counter(bucket(r.get("duration")) for r in rows)
        print("    length   " + ", ".join(f"{k}: {v}/{len(hits)} (set {la[k]}/{len(rows)})" for k, v in lb.most_common(3)))
        fm = Counter(r["formula"] for r in hits).most_common(3)
        print("    formula  " + ", ".join(f"{k}: {v}" for k, v in fm))
        tg = Counter(t for r in hits for t in (r.get("hashtags") or []) if t not in {"fyp", "foryou", "foryoupage", "viral", "fypシ", "xyzbca"})
        print("    hashtags " + (", ".join(f"#{k} ({v})" for k, v in tg.most_common(6)) or "-"))
        mu = Counter(r.get("music") for r in hits if r.get("music") and "original" not in str(r.get("music")).lower())
        if mu: print("    sounds   " + ", ".join(f"{k} ({v})" for k, v in mu.most_common(3)))
        shallow = [r for r in hits if r["quality"] == "shallow"]
        if shallow:
            print(f"    caution  {len(shallow)} outlier(s) have low share AND save rate - probably one push, not a repeatable idea")
    if skipped:
        print(f"\n  skipped (< 4 videos): {', '.join(skipped)}")

if __name__ == "__main__":
    main()
