#!/usr/bin/env python3
"""analytics.py - read a TikTok Studio export (or any per-video table) and say what actually drives YOUR views.

Works with English or Indonesian column names, CSV or XLSX (XLSX needs openpyxl), and with the
normalized JSON from fetch.py. Pure stdlib for CSV/JSON.

    python3 analytics.py export.csv
    python3 analytics.py export.xlsx --json
    python3 analytics.py data.json                  # fetch.py profile output (public numbers only)

Two shapes are detected automatically:
  per-video  (has a title/caption/link column)  -> per-video diagnostics, quartile comparison, patterns
  daily      (date rows, no titles)             -> trend, weekday pattern, best/worst days

Per-video metrics computed (only when the inputs exist - nothing is invented):
  hold      = avg watch time / duration           (the closest public-safe proxy for completion)
  er        = (likes+comments+shares+saves)/views
  share     = shares/views     save = saves/views   (the two signals TikTok weights most heavily)
  f_per_1k  = new followers per 1,000 views       (does this format convert viewers into followers?)
  fyp       = % of views from For You             (is distribution working at all?)

Reference bands for hold are rough creator-reported ranges, NOT TikTok data:
  <15s 40-60% | 15-30s 30-40% | 30-60s 20-30% | 60s+ 5-20%.  Compare against your OWN median first.
"""
import csv, json, os, re, statistics, sys
from collections import defaultdict
from datetime import datetime

ALIASES = {
    "title":    ["video title", "title", "caption", "video caption", "judul", "judul video", "keterangan", "deskripsi", "description", "video link", "link", "tautan"],
    "date":     ["date", "post time", "posted", "publish time", "create time", "tanggal", "waktu posting", "waktu unggah", "diposting"],
    "views":    ["video views", "views", "total views", "play count", "tayangan video", "tayangan", "penayangan", "jumlah tayangan", "ditonton"],
    "likes":    ["likes", "like", "suka", "jumlah suka"],
    "comments": ["comments", "comment", "komentar"],
    "shares":   ["shares", "share", "bagikan", "dibagikan", "dibagikan ulang", "pembagian"],
    "saves":    ["favorites", "saves", "add to favorites", "favorit", "disimpan", "simpan", "collects"],
    "avg_watch":["average watch time", "avg watch time", "average time watched", "rata-rata waktu tonton", "waktu tonton rata-rata", "rata-rata durasi tonton"],
    "full_pct": ["watched full video", "full video watched", "completion rate", "menonton video penuh", "menonton sampai selesai", "tingkat penyelesaian"],
    "duration": ["duration", "video duration", "length", "durasi", "durasi video"],
    "followers":["new followers", "followers gained", "pengikut baru"],
    "fyp":      ["for you", "for you page", "fyp", "untuk anda", "untukmu", "beranda untukmu"],
    "profile":  ["profile views", "kunjungan profil", "tayangan profil"],
    "reach":    ["reached audience", "reach", "jangkauan", "penonton yang dijangkau"],
}

def key(h):
    h = re.sub(r"\s+", " ", re.sub(r"[\(\)\[\]%:_]", " ", h.lower())).strip()
    for k, al in ALIASES.items():
        if h in al: return k
    for k, al in ALIASES.items():
        if any(h.startswith(x) for x in al): return k
    return None

def tonum(v):
    if v is None: return None
    if isinstance(v, (int, float)): return float(v)
    s = str(v).strip().lower()
    if not s or s in {"-", "--", "n/a"}: return None
    m = re.match(r"^(\d+):(\d{2})(?::(\d{2}))?$", s)        # 0:23 or 1:02:03
    if m:
        a, b, c = m.groups()
        return float(a) * 3600 + float(b) * 60 + float(c) if c else float(a) * 60 + float(b)
    s = s.replace("s", "").replace("detik", "").strip()
    pct = s.endswith("%"); s = s.rstrip("%").strip()
    mult = 1
    for suf, mu in (("rb", 1e3), ("jt", 1e6), ("k", 1e3), ("m", 1e6)):
        if s.endswith(suf): s, mult = s[: -len(suf)].strip(), mu; break
    if s.count(",") and s.count("."):  s = s.replace(",", "") if s.rfind(".") > s.rfind(",") else s.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", s): s = s.replace(".", "")        # 12.345 (id-ID thousands)
    elif re.fullmatch(r"\d{1,3}(,\d{3})+", s): s = s.replace(",", "")          # 12,345 (en-US thousands)
    elif s.count(",") == 1: s = s.replace(",", ".")                              # 31,5 (id-ID decimal)
    try: return float(s) * mult
    except ValueError: return None

def todate(v):
    if not v: return None
    s = str(v).strip()
    for f in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d", "%Y%m%d", "%d/%m/%Y %H:%M", "%d/%m/%Y",
              "%m/%d/%Y %H:%M", "%m/%d/%Y", "%d-%m-%Y", "%b %d, %Y", "%B %d", "%d %B %Y"):
        try: return datetime.strptime(s[:len(datetime.now().strftime(f))] if "%B" not in f else s, f)
        except ValueError: continue
    try: return datetime.fromisoformat(s.replace("Z", ""))
    except ValueError: return None

def load(path):
    if path.lower().endswith(".json"):
        d = json.load(open(path, encoding="utf-8"))
        d = d if isinstance(d, list) else [d]
        return [{"title": x.get("caption") or x.get("url"), "date": x.get("upload_date"), "views": x.get("views"), "likes": x.get("likes"),
                 "comments": x.get("comments"), "shares": x.get("shares"), "saves": x.get("saves"), "duration": x.get("duration"),
                 "url": x.get("url")} for x in d]
    if path.lower().endswith((".xlsx", ".xlsm")):
        try:
            import openpyxl
        except ImportError:
            sys.exit("XLSX needs openpyxl (pip install openpyxl) - or export/save as CSV.")
        ws = openpyxl.load_workbook(path, data_only=True).active
        rows = [[c for c in r] for r in ws.iter_rows(values_only=True)]
    else:
        raw = open(path, encoding="utf-8-sig", errors="replace").read()
        dialect = csv.Sniffer().sniff(raw[:4096], delimiters=",;\t") if raw else csv.excel
        rows = list(csv.reader(raw.splitlines(), dialect))
    hi = next((i for i, r in enumerate(rows[:15]) if sum(1 for c in r if c and key(str(c))) >= 2), None)
    if hi is None: sys.exit("could not find a header row with known TikTok columns. Columns seen: " + ", ".join(map(str, rows[0] if rows else [])))
    hdr = [key(str(c)) if c is not None else None for c in rows[hi]]
    out = []
    for r in rows[hi + 1:]:
        if not any(r): continue
        rec = {}
        for k, v in zip(hdr, r):
            if k and k not in rec: rec[k] = v
        out.append(rec)
    return out

def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None

def fmt(v, p=1, suf=""):
    return "-" if v is None else f"{v:,.{p}f}{suf}"

def per_video(recs, as_json):
    rows = []
    for r in recs:
        v = tonum(r.get("views"))
        if not v: continue
        g = {k: tonum(r.get(k)) for k in ("likes", "comments", "shares", "saves", "avg_watch", "full_pct", "duration", "followers", "fyp")}
        d = todate(r.get("date"))
        row = {"title": str(r.get("title") or "")[:80], "date": d.isoformat() if d else None, "views": v, **g}
        row["hold"] = round(100 * g["avg_watch"] / g["duration"], 1) if g["avg_watch"] and g["duration"] else None
        eng = [g[k] for k in ("likes", "comments", "shares", "saves") if g[k] is not None]
        row["er"] = round(100 * sum(eng) / v, 2) if eng else None
        row["share"] = round(100 * g["shares"] / v, 3) if g["shares"] is not None else None
        row["save"] = round(100 * g["saves"] / v, 3) if g["saves"] is not None else None
        row["f_per_1k"] = round(1000 * g["followers"] / v, 2) if g["followers"] is not None else None
        row["_dt"] = d
        rows.append(row)
    if not rows: sys.exit("no rows with views")
    rows.sort(key=lambda x: -x["views"])
    n = len(rows); q = max(1, n // 4)
    top, bot = rows[:q], rows[-q:]
    metrics = ["views", "hold", "full_pct", "er", "share", "save", "f_per_1k", "duration", "fyp"]
    comp = {m: (med(x[m] for x in top), med(x[m] for x in bot), med(x[m] for x in rows)) for m in metrics}
    for r in rows:
        vm = comp["views"][2]
        r["multiple"] = round(r["views"] / vm, 2) if vm else None
        flags = []
        if r["hold"] is not None and comp["hold"][2] and r["hold"] < 0.7 * comp["hold"][2]: flags.append("hook/pacing leak (hold well below your median)")
        if r["fyp"] is not None and r["fyp"] < 40: flags.append("low For You share - distribution stalled (check eligibility/originality)")
        if r["share"] is not None and comp["share"][2] and r["share"] > 2 * comp["share"][2]: flags.append("share magnet - make a sequel")
        if r["save"] is not None and comp["save"][2] and r["save"] > 2 * comp["save"][2]: flags.append("save magnet - reference value, make a series")
        if r["multiple"] and r["multiple"] >= 3: flags.append("outlier >=3x your median")
        r["flags"] = flags
    wk = defaultdict(list); hr = defaultdict(list)
    for r in rows:
        if r["_dt"]:
            wk[r["_dt"].strftime("%a")].append(r["views"])
            if r["_dt"].hour or r["_dt"].minute: hr[r["_dt"].hour].append(r["views"])
    lens = defaultdict(list)
    for r in rows:
        if r["duration"]:
            b = "<15s" if r["duration"] < 15 else "15-30s" if r["duration"] < 30 else "30-60s" if r["duration"] < 60 else "60-90s" if r["duration"] < 90 else "90s+"
            lens[b].append(r["views"])
    result = {"n": n, "quartile_compare": {m: {"top": t, "bottom": b, "all": a} for m, (t, b, a) in comp.items()},
              "by_length": {k: {"n": len(v), "median_views": med(v)} for k, v in lens.items()},
              "by_weekday": {k: {"n": len(v), "median_views": med(v)} for k, v in wk.items()},
              "by_hour": {k: {"n": len(v), "median_views": med(v)} for k, v in sorted(hr.items())},
              "videos": [{k: v for k, v in r.items() if k != "_dt"} for r in rows]}
    if as_json:
        print(json.dumps(result, indent=1, ensure_ascii=False, default=str)); return
    print(f"\n  {n} videos. Median views {fmt(comp['views'][2], 0)}.\n")
    print("  TOP QUARTILE vs BOTTOM QUARTILE (medians)")
    names = {"views": "views", "hold": "hold %", "full_pct": "full-watch %", "er": "engagement %", "share": "share %", "save": "save %",
             "f_per_1k": "follows/1k", "duration": "length s", "fyp": "For You %"}
    for m in metrics:
        t, b, a = comp[m]
        if t is None and b is None: continue
        ratio = f"  ({t / b:.1f}x)" if t and b else ""
        print(f"    {names[m]:<14} top {fmt(t, 2):>10}   bottom {fmt(b, 2):>10}   all {fmt(a, 2):>10}{ratio}")
    gaps = sorted(((comp[m][0] / comp[m][1], m) for m in ("hold", "share", "save", "er", "full_pct", "f_per_1k", "fyp") if comp[m][0] and comp[m][1] and comp[m][0] / comp[m][1] > 1.15), reverse=True)
    if not gaps:
        print("\n  No quality metric separates winners from losers by >15%. Views here are driven by topic/timing luck - test hooks and topics, not polish.")
    if gaps:
        print(f"\n  BIGGEST SEPARATOR: {names[gaps[0][1]]} ({gaps[0][0]:.1f}x). That is the lever your winners pull and your losers don't.")
    if lens:
        print("\n  BY LENGTH  " + "   ".join(f"{k}: {fmt(v['median_views'], 0)} (n={v['n']})" for k, v in sorted(result["by_length"].items(), key=lambda kv: ["<15s", "15-30s", "30-60s", "60-90s", "90s+"].index(kv[0]))))
    if wk and n >= 14:
        print("  BY WEEKDAY " + "   ".join(f"{k}: {fmt(v['median_views'], 0)} (n={v['n']})" for k, v in result["by_weekday"].items()))
    elif wk:
        print("  (weekday/hour patterns hidden: need >= 14 videos before they mean anything)")
    if hr and n >= 20:
        best = sorted(result["by_hour"].items(), key=lambda kv: -(kv[1]["median_views"] or 0))[:3]
        print("  BEST HOURS " + "   ".join(f"{h:02d}:00 {fmt(v['median_views'], 0)} (n={v['n']})" for h, v in best) + "   (your timezone as exported)")
    print("\n  VIDEOS (by views)")
    for r in rows[:25]:
        print(f"    {fmt(r['views'], 0):>10}  {r['multiple'] or '-':>5}x  hold {fmt(r['hold'])}%  share {fmt(r['share'], 2)}%  save {fmt(r['save'], 2)}%  | {r['title'][:50]}")
        for f in r["flags"]: print(f"               -> {f}")
    if n > 25: print(f"    ... {n - 25} more (use --json)")

def daily(recs, as_json):
    rows = []
    for r in recs:
        d = todate(r.get("date")); v = tonum(r.get("views"))
        if d and v is not None: rows.append((d, v, tonum(r.get("profile")), tonum(r.get("likes")), tonum(r.get("followers"))))
    rows.sort()
    if not rows: sys.exit("no dated rows with views")
    half = len(rows) // 2
    a, b = sum(x[1] for x in rows[:half]), sum(x[1] for x in rows[half:])
    wk = defaultdict(list)
    for d, v, *_ in rows: wk[d.strftime("%a")].append(v)
    res = {"days": len(rows), "first_half_views": a, "second_half_views": b, "trend_pct": round(100 * (b - a) / a, 1) if a else None,
           "by_weekday": {k: med(v) for k, v in wk.items()}, "best_days": [(d.date().isoformat(), v) for d, v, *_ in sorted(rows, key=lambda x: -x[1])[:5]]}
    if as_json:
        print(json.dumps(res, indent=1, default=str)); return
    print(f"\n  {len(rows)} days. Views first half {a:,.0f} -> second half {b:,.0f} ({fmt(res['trend_pct'])}%)")
    print("  median views by weekday: " + "  ".join(f"{k} {v:,.0f}" for k, v in res["by_weekday"].items()))
    print("  best days: " + ", ".join(f"{d} ({v:,.0f})" for d, v in res["best_days"]))
    print("  Spikes usually trace to ONE video. Match these dates to the per-video export (Content tab) to see which.")

def main():
    a = sys.argv[1:]
    if not a or not os.path.exists(a[0]):
        print(__doc__); sys.exit(0)
    recs = load(a[0])
    has_title = any(r.get("title") for r in recs)
    (per_video if has_title else daily)(recs, "--json" in a)

if __name__ == "__main__":
    main()
