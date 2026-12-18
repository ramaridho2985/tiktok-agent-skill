#!/usr/bin/env python3
"""deadair.py - turn a transcript (SRT/VTT) into a TikTok edit decision list: what to cut, with timecodes.

TikTok pacing is brutal: a 0.6s pause that is fine on YouTube is a swipe on TikTok. Defaults are tuned
for short-form talking-head video. English + Indonesian filler detection.

    python3 deadair.py video.srt
    python3 deadair.py video.srt --gap 0.45 --json
    python3 deadair.py video.srt --edl cuts.edl            # also writes a CMX3600-style EDL (keep-list) for Premiere/Resolve
    python3 deadair.py video.srt --target 58               # tells you what to cut to land under 58s

Reports:
  INTRO      seconds before the first line that carries content (greeting / self-intro / "jadi hari ini")
  GAPS       silences longer than --gap (default 0.5s) between captions
  FILLERS    um/uh/eh/emm/jadi/kayak/gitu/basically/like... lines that are mostly filler
  RETAKES    consecutive lines that start the same way (you restarted the sentence) - keep the last
  CTA-EARLY  "follow dulu"/"subscribe"/"link in bio" before the payoff - the classic mid-video cliff
  RUNTIME    before -> after, and how far from --target

Get a transcript: CapCut auto-captions -> export SRT; or `whisper video.mp4 --output_format srt`; or
fetch.py download <url> (TikTok auto-captions when present).
"""
import json, re, sys

FILLER_WORDS = {"um", "umm", "uh", "uhh", "er", "erm", "ah", "eh", "emm", "em", "hmm", "mm", "like", "basically", "literally",
                "actually", "so", "okay", "ok", "right", "yeah", "you know", "i mean", "kind of", "sort of",
                "jadi", "kayak", "gitu", "gini", "apa", "apa namanya", "nah", "terus", "trus", "sebenernya", "sebenarnya",
                "pokoknya", "intinya", "anu", "ya", "kan", "sih", "deh", "dong", "oke", "gimana ya", "apa ya"}
INTRO = re.compile(r"\b(hi|hey|hello|what'?s up|welcome( back)?|my name is|in today'?s video|so today|hai|halo+|haloo|assalamualaikum|"
                   r"selamat (pagi|siang|sore|malam)|balik lagi|kembali lagi|di video (ini|kali ini)|jadi hari ini|kenalin|nama (aku|saya|gue))\b", re.I)
CTA = re.compile(r"\b(follow|subscribe|like (and|&) (follow|share)|link in (my )?bio|jangan lupa (follow|like|share|klik)|follow dulu|"
                 r"klik (link|keranjang)|cek (link|bio)|save (video )?ini dulu)\b", re.I)

def parse(path):
    txt = open(path, encoding="utf-8-sig", errors="replace").read()
    out = []
    for blk in re.split(r"\n\s*\n", txt):
        m = re.search(r"(?:(\d+):)?(\d+):(\d+)[,.](\d+)\s*-->\s*(?:(\d+):)?(\d+):(\d+)[,.](\d+)", blk)
        if not m: continue
        g = [int(x) if x else 0 for x in m.groups()]
        st = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        en = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        lines = blk.splitlines()
        i = next(k for k, l in enumerate(lines) if "-->" in l)
        text = re.sub(r"<[^>]+>", "", " ".join(lines[i + 1:])).strip()
        if text: out.append({"start": st, "end": en, "text": text})
    return out

def tc(s, fps=30):
    h, r = divmod(s, 3600); m, r = divmod(r, 60); sec = int(r); fr = int(round((r - sec) * fps)) % fps
    return f"{int(h):02d}:{int(m):02d}:{sec:02d}:{fr:02d}"

def hms(s): return f"{int(s // 60)}:{s % 60:05.2f}"

def filler_ratio(t):
    w = re.findall(r"[a-z']+", t.lower())
    if not w: return 1.0
    joined = " ".join(w)
    n = sum(1 for x in w if x in FILLER_WORDS)
    n += sum(2 for p in ("you know", "i mean", "kind of", "sort of", "apa namanya", "gimana ya", "apa ya") if p in joined)
    return min(1.0, n / len(w))

def norm_start(t, k=3):
    return " ".join(re.findall(r"[a-z0-9']+", t.lower())[:k])

def main():
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    def opt(n, d):
        if n in a:
            i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return type(d)(v) if d is not None else v
        return d
    gap_t, target, edl = opt("--gap", 0.5), opt("--target", 0.0), opt("--edl", None)
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    caps = parse(a[0])
    if not caps: sys.exit("no captions parsed")
    total = caps[-1]["end"]
    cuts = []

    intro_end = 0.0
    for c in caps[:4]:
        if INTRO.search(c["text"]) or filler_ratio(c["text"]) > 0.6: intro_end = c["end"]
        else: break
    if caps[0]["start"] > 0.3: cuts.append({"type": "LEAD-IN", "start": 0.0, "end": caps[0]["start"], "why": "silence before first word"})
    if intro_end: cuts.append({"type": "INTRO", "start": caps[0]["start"], "end": intro_end, "why": "greeting/self-intro before content - start on the hook"})

    for p, n in zip(caps, caps[1:]):
        g = n["start"] - p["end"]
        if g > gap_t and n["start"] > intro_end:
            cuts.append({"type": "GAP", "start": p["end"] + 0.08, "end": n["start"] - 0.05, "why": f"{g:.2f}s silence"})
    for c in caps:
        if c["start"] < intro_end: continue
        fr = filler_ratio(c["text"])
        if fr >= 0.6 and len(c["text"].split()) <= 6:
            cuts.append({"type": "FILLER", "start": c["start"], "end": c["end"], "why": f"'{c['text']}' ({int(fr * 100)}% filler)"})
    for i in range(len(caps) - 1):
        if caps[i]["start"] < intro_end: continue
        s1, s2 = norm_start(caps[i]["text"]), norm_start(caps[i + 1]["text"])
        if s1 and s1 == s2 and len(s1.split()) >= 2:
            cuts.append({"type": "RETAKE", "start": caps[i]["start"], "end": caps[i + 1]["start"], "why": f"restart: '{caps[i]['text'][:50]}' -> keep the next take"})
    payoff_at = total * 0.75
    for c in caps:
        if CTA.search(c["text"]) and c["start"] < payoff_at and c["start"] > intro_end:
            cuts.append({"type": "CTA-EARLY", "start": c["start"], "end": c["end"], "why": f"'{c['text'][:60]}' - move the ask after the payoff (or cut)"})

    cuts.sort(key=lambda x: x["start"])
    merged = []
    for c in cuts:
        if merged and c["start"] <= merged[-1]["end"] + 0.05:
            m = merged[-1]; m["end"] = max(m["end"], c["end"]); m["type"] += "+" + c["type"]; m["why"] += "; " + c["why"]
        else: merged.append(dict(c))
    
    keep, t = [], 0.0
    for c in merged:
        if c["start"] > t: keep.append((t, c["start"]))
        t = max(t, c["end"])
    if t < total: keep.append((t, total))
    keep = [(s, e) for s, e in keep if e - s >= 0.25]   # drop sub-quarter-second slivers between cuts

    after = sum(e - s for s, e in keep); removed = total - after
    res = {"runtime_before": round(total, 2), "runtime_after": round(after, 2), "removed": round(removed, 2), "cuts": merged,
           "keep": [{"start": round(s, 3), "end": round(e, 3)} for s, e in keep]}
    if edl:
        lines = ["TITLE: tiktok-agent deadair keep-list", "FCM: NON-DROP FRAME", ""]
        rec = 0.0
        for i, (s, e) in enumerate(keep, 1):
            lines.append(f"{i:03d}  AX       V     C        {tc(s)} {tc(e)} {tc(rec)} {tc(rec + e - s)}")
            rec += e - s
        open(edl, "w").write("\n".join(lines) + "\n")
    if as_json:
        print(json.dumps(res, indent=1, ensure_ascii=False)); return
    print(f"\n  RUNTIME  {hms(total)} -> {hms(after)}  (-{removed:.1f}s, {100 * removed / total:.0f}%)")
    if target:
        diff = after - target
        print(f"  TARGET   {target:g}s: " + (f"still {diff:.1f}s over - cut the weakest body beat, not the hook" if diff > 0 else f"under by {-diff:.1f}s"))
        if 55 <= target <= 65: print("           note: Creator Rewards needs videos of at least 1 minute - landing at 58s forfeits it")
    print(f"\n  {'#':>3}  {'IN':>8}  {'OUT':>8}  TYPE         WHY")
    for i, c in enumerate(merged, 1):
        print(f"  {i:>3}  {hms(c['start']):>8}  {hms(c['end']):>8}  {c['type']:<12} {c['why'][:90]}")
    if edl: print(f"\n  wrote keep-list EDL ({len(keep)} events) -> {edl}")
    print()

if __name__ == "__main__":
    main()
