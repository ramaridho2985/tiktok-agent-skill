#!/usr/bin/env python3
"""retention.py - read a TikTok retention curve and name the exact second people left, and what was said there.

TikTok Studio shows the curve per video (Analytics -> the video -> Retention) but does not export it.
Get the points by reading them off the graph (or have Claude read a screenshot), then:

    python3 retention.py --points "0:100,1:78,2:66,3:58,5:51,8:44,12:40,20:33,30:28"
    python3 retention.py curve.csv                       # two columns: second,percent
    python3 retention.py curve.csv --srt video.srt       # adds what was being SAID at each cliff
    python3 retention.py --points "..." --duration 34 --json

What it reports:
  HOOK HOLD    % still watching at 1s and 3s. The first-second drop is the swipe decision.
  CLIFFS       the steepest drops after the hook (per-second slope), with the line spoken there
  SLIDE        steady decay rate in the body (%/s). A steep slide = pacing, not hook.
  END          % at the end, and whether the tail rises (rewatch/loop signal)
"""
import json, re, sys

def parse_points(s):
    pts = []
    for part in re.split(r"[,\n;]+", s.strip()):
        if not part.strip(): continue
        a, b = re.split(r"[:=\s]+", part.strip())[:2]
        pts.append((ts(a), float(b.rstrip("%"))))
    return sorted(pts)

def ts(x):
    x = x.strip()
    if ":" in x and re.match(r"^\d+:\d{2}$", x):
        m, s = x.split(":"); return int(m) * 60 + int(s)
    return float(x.rstrip("s"))

def load_csv(path):
    rows = []
    for line in open(path, encoding="utf-8-sig"):
        cells = re.split(r"[,;\t]", line.strip())
        if len(cells) < 2: continue
        try: rows.append((ts(cells[0]), float(cells[1].rstrip("%"))))
        except ValueError: continue
    return sorted(rows)

def load_srt(path):
    txt = open(path, encoding="utf-8-sig", errors="replace").read()
    out = []
    for blk in re.split(r"\n\s*\n", txt):
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", blk)
        if not m: continue
        g = list(map(int, m.groups()))
        st = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        en = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        line = " ".join(l for l in blk.splitlines()[blk.splitlines().index(next(l for l in blk.splitlines() if "-->" in l)) + 1:]).strip()
        out.append((st, en, line))
    return out

def at(pts, t):
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t0 <= t <= t1:
            return v0 + (v1 - v0) * ((t - t0) / (t1 - t0) if t1 > t0 else 0)
    return pts[-1][1] if t > pts[-1][0] else pts[0][1]

def said(srt, t, window=1.5):
    hits = [l for st, en, l in srt if st - window <= t <= en + window]
    return " / ".join(hits)[:140] if hits else None

def main():
    a = sys.argv[1:]
    def opt(n):
        if n in a:
            i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
    pts_s, srt_p, dur = opt("--points"), opt("--srt"), opt("--duration")
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    if pts_s: pts = parse_points(pts_s)
    elif a: pts = load_csv(a[0])
    else: print(__doc__); sys.exit(0)
    if len(pts) < 3: sys.exit("need at least 3 points")
    if pts[0][0] > 0: pts.insert(0, (0.0, 100.0))
    end_t = float(dur) if dur else pts[-1][0]
    srt = load_srt(srt_p) if srt_p else []

    h1, h3 = round(at(pts, 1), 1), round(at(pts, 3), 1)
    slopes = []
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t1 <= t0: continue
        slopes.append(((v0 - v1) / (t1 - t0), t0, t1, v0, v1))
    body = [s for s in slopes if s[1] >= 3]
    cliffs = sorted([s for s in body], key=lambda s: -s[0])[:3]
    med_slope = sorted(s[0] for s in body)[len(body) // 2] if body else 0
    cliffs = [c for c in cliffs if c[0] > max(1.8 * med_slope, 0.5)]
    end_v = round(at(pts, end_t), 1)
    tail_rise = len(pts) >= 3 and pts[-1][1] > pts[-2][1]

    res = {"hold_1s": h1, "hold_3s": h3, "body_slide_pct_per_s": round(med_slope, 2), "end_pct": end_v, "tail_rises": tail_rise,
           "cliffs": [{"from_s": c[1], "to_s": c[2], "drop_pct": round(c[3] - c[4], 1), "pct_per_s": round(c[0], 2), "said": said(srt, c[1]) if srt else None} for c in cliffs]}
    if as_json:
        print(json.dumps(res, indent=1, ensure_ascii=False)); return

    print("\n  HOOK HOLD")
    print(f"    at 1s  {h1}%   " + ("leak: the first frame/line is losing the swipe decision" if h1 < 70 else "ok"))
    print(f"    at 3s  {h3}%   " + ("leak: the hook doesn't open a loop strong enough to stay for" if h3 < 50 else "ok"))
    if srt:
        first = said(srt, 0.5, 1.0)
        if first: print(f"    opening line: \"{first}\"")
    print(f"\n  SLIDE  {res['body_slide_pct_per_s']} %/s in the body " + ("(steep - pacing: cut setup, add a re-hook every 5-8s)" if med_slope > 2.5 else "(steady)"))
    if cliffs:
        print("\n  CLIFFS")
        for c in res["cliffs"]:
            print(f"    {c['from_s']:>5}s -> {c['to_s']}s   -{c['drop_pct']}%  ({c['pct_per_s']}%/s)")
            if c["said"]: print(f"            said: \"{c['said']}\"")
    else:
        print("\n  CLIFFS  none - the curve decays smoothly after the hook")
    print(f"\n  END    {end_v}% at {end_t:g}s" + ("   tail rises: people rewatch - the loop works" if tail_rise else ""))
    worst = "HOOK (1s)" if h1 < 70 else "HOOK (3s)" if h3 < 50 else "CLIFF at %ss" % cliffs[0][1] if cliffs else "SLIDE" if med_slope > 2.5 else "nothing obvious"
    print(f"\n  FIX FIRST: {worst}\n")

if __name__ == "__main__":
    main()
