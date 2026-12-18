#!/usr/bin/env python3
"""clips.py - find the TikToks already hiding inside a long video, podcast or LIVE replay.

Reads a transcript (SRT/VTT), proposes self-contained segments that work as standalone TikToks,
ranks them, and flags the ones that need a new first line.

    python3 clips.py long.srt                          # default: 20-75s clips, top 8
    python3 clips.py long.srt --min 25 --max 90 --top 12
    python3 clips.py long.srt --rewards                # only >= 61s clips (Creator Rewards eligible)
    python3 clips.py long.srt --json

Each candidate is scored on:
  OPEN      how hook-like its first line is (reuses tt-script/hookscore.py when present)
  STANDALONE starts without a dangling reference ("and so", "itu tadi", "like I said", "dia") and
             ends on a complete thought
  DENSITY   words per second (energy) - TikTok talking pace is ~2.5-3.5 w/s
  PAYOFF    contains a concrete takeaway: a number, a step, a verdict, a story turn
A candidate whose OPEN is weak but everything else is strong gets the tag NEEDS NEW HOOK: write a new
first line (and on-screen text) for it rather than discarding it - that is where most clips are won.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "tt-script"), HERE, os.path.join(HERE, "..", "scripts")]
try:
    import hookscore
    def open_score(t): return hookscore.score(t)[1]
except Exception:
    def open_score(t):
        s = 40 + (15 if re.search(r"\d", t) else 0) + (15 if "?" in t else 0) + (10 if re.search(r"\b(you|kamu|kalian)\b", t, re.I) else 0)
        return min(100, s)

DANGLING = re.compile(r"^\s*(and|but|so|because|which|that'?s why|like i said|as i said|he|she|they|it|this one|"
                      r"dan|tapi|terus|trus|jadi|karena|soalnya|yang tadi|itu tadi|kayak yang aku bilang|dia|mereka|nah itu)\b", re.I)
PAYOFF = re.compile(r"(\d|\b(step|first|second|finally|the trick|the reason|turns out|lesson|rule|never|always|"
                    r"langkah|pertama|kedua|akhirnya|triknya|alasannya|ternyata|pelajaran|aturannya|jangan pernah|selalu|kuncinya|intinya)\b)", re.I)
END_OK = re.compile(r"[.!?…]\s*$|\b(that'?s it|done|gitu aja|selesai|udah)\s*[.!]?\s*$", re.I)

def parse(path):
    txt = open(path, encoding="utf-8-sig", errors="replace").read()
    out = []
    for blk in re.split(r"\n\s*\n", txt):
        m = re.search(r"(?:(\d+):)?(\d+):(\d+)[,.](\d+)\s*-->\s*(?:(\d+):)?(\d+):(\d+)[,.](\d+)", blk)
        if not m: continue
        g = [int(x) if x else 0 for x in m.groups()]
        lines = blk.splitlines(); i = next(k for k, l in enumerate(lines) if "-->" in l)
        t = re.sub(r"<[^>]+>", "", " ".join(lines[i + 1:])).strip()
        if t: out.append((g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000, t))
    # merge auto-caption fragments into sentence-ish units
    merged, buf = [], None
    for s, e, t in out:
        if buf and not re.search(r"[.!?…]$", buf[2]) and e - buf[0] < 12:
            buf = (buf[0], e, buf[2] + " " + t)
        else:
            if buf: merged.append(buf)
            buf = (s, e, t)
    if buf: merged.append(buf)
    return merged

def hms(s): return f"{int(s // 3600):d}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}" if s >= 3600 else f"{int(s // 60)}:{s % 60:05.2f}"

def main():
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    def opt(n, d):
        if n in a:
            i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return type(d)(v)
        return d
    mn, mx, top = opt("--min", 20.0), opt("--max", 75.0), opt("--top", 8)
    if "--rewards" in a: mn, mx = max(mn, 61.0), max(mx, 150.0)
    units = parse(a[0])
    cands = []
    for i in range(len(units)):
        for j in range(i, len(units)):
            dur = units[j][1] - units[i][0]
            if dur > mx: break
            if dur < mn: continue
            text = " ".join(u[2] for u in units[i:j + 1])
            first = units[i][2]
            o = open_score(first)
            last = units[j][2]
            ends_clean = END_OK.search(last) and not DANGLING.search(last) and not last.rstrip().endswith(",")
            standalone = (0 if DANGLING.search(first) else 50) + (50 if ends_clean else 15)
            wps = len(text.split()) / dur
            density = max(0, min(100, 100 - abs(wps - 3.0) * 40))
            payoff = min(100, 30 * len(PAYOFF.findall(text)))
            total = round(0.35 * o + 0.25 * standalone + 0.15 * density + 0.25 * payoff)
            cands.append({"start": units[i][0], "end": units[j][1], "dur": round(dur, 1), "score": total, "open": o,
                          "standalone": standalone, "density": round(density), "payoff": payoff, "wps": round(wps, 2),
                          "first_line": first, "last_line": units[j][2], "needs_new_hook": o < 52 and standalone >= 70 and payoff >= 60})
    cands.sort(key=lambda c: -c["score"])
    picked = []
    for c in cands:
        if all(c["end"] <= p["start"] or c["start"] >= p["end"] for p in picked): picked.append(c)
        if len(picked) >= top: break
    if "--json" in a:
        print(json.dumps(picked, indent=1, ensure_ascii=False)); return
    if not picked: sys.exit(f"no segment between {mn}-{mx}s found - widen --min/--max")
    print(f"\n  {len(picked)} clip candidates ({mn:g}-{mx:g}s), best first\n")
    for k, c in enumerate(picked, 1):
        tag = "  NEEDS NEW HOOK" if c["needs_new_hook"] else ""
        print(f"  {k}. {hms(c['start'])} -> {hms(c['end'])}  ({c['dur']}s)  score {c['score']}{tag}")
        print(f"     open {c['open']}  standalone {c['standalone']}  density {c['density']} ({c['wps']} w/s)  payoff {c['payoff']}")
        print(f"     first: \"{c['first_line'][:110]}\"")
        print(f"     last:  \"{c['last_line'][:110]}\"\n")
    print("  Cut with: ffmpeg -ss <start> -to <end> -i long.mp4 -vf \"crop=ih*9/16:ih,scale=1080:1920\" -c:a aac clip.mp4")
    print("  (center crop - reframe on the speaker's face if they are off-center)\n")

if __name__ == "__main__":
    main()
