#!/usr/bin/env python3
"""hookscore.py - score a TikTok hook (first 1-3 seconds) before you film it.

English and Indonesian. Pure Python 3 stdlib.

Six properties, 0-100 each. Verdict = 65% mean + 35% weakest property. The weakest-link weighting is
deliberate: a hook with five strong properties and one dead one leaks at the dead one.

    python3 hookscore.py --hook "one line"                      # score one hook
    python3 hookscore.py hooks.txt                               # one hook per line, ranked
    python3 hookscore.py hooks.txt --keyword "skincare murah"    # also checks search phrase is up front
    python3 hookscore.py --hook "..." --text "on-screen text"    # checks spoken vs on-screen alignment
    python3 hookscore.py hooks.txt --json                        # machine-readable

Properties:
  SPECIFICITY  numbers, prices, names, dates instead of hype adjectives
  ADDRESS      talks to one viewer ("you"/"kamu") early
  STAKES       something to lose/gain, a cost, a deadline
  CURIOSITY    an open loop that is not closed in the same line
  BREVITY      5-16 spoken words: what fits in ~3 seconds at TikTok talking pace (~2.7-3.3 words/sec)
  SEARCH       (only with --keyword) the search phrase appears in the first ~8 words

HONEST LIMITS. This is a heuristic about WORDING. It catches weak hooks (vague, slow, self-closing,
greeting-first) well. It cannot see your first frame, your face, the motion, or the sound - which on
TikTok matter as much as the words. A low score is a reason to rewrite; a high score is not a promise.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))

def find_asset(name):
    for d in (HERE, os.path.join(HERE, "..", "tt-script"), os.path.join(HERE, "..", "scripts")):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    sys.exit(f"cannot find {name} next to {HERE}")

FORMULAS = json.load(open(find_asset("hooks.json"), encoding="utf-8"))["hooks"]

FILLER = {"basically","actually","literally","just","really","very","so","kind","sort","like","guys","hey",
          "welcome","today","video","subscribe","follow","channel","um","uh",
          "hai","halo","haloo","guys","gaes","teman-teman","temen-temen","kali","ini","jadi","nah","oke","ok",
          "sebenarnya","sebenernya","banget","sih","dong","deh","kayak","gitu","eh","emm","hmm","pokoknya"}
GREETING = re.compile(r"^\s*(hi|hey|hello|what'?s up|welcome|hai|halo|haloo+|assalamualaikum|selamat (pagi|siang|sore|malam)|guys|gaes|so today|jadi hari ini|di video (ini|kali ini))\b", re.I)
VAGUE = {"amazing","incredible","insane","crazy","huge","massive","game","changer","secret","powerful","ultimate",
         "best","revolutionary","unbelievable","viral","epic","awesome",
         "keren","mantap","gila","parah","luar","biasa","terbaik","dahsyat","ajaib","bombastis","wow","viral","gokil"}
CONCRETE = re.compile(r"(\b\d[\d.,]*\s?(%|k|rb|ribu|jt|juta|m|x|s|detik|menit|jam|hari|minggu|bulan|tahun|seconds?|minutes?|hours?|days?|weeks?|months?|years?)?\b|\brp\.?\s?\d|\$\d)", re.I)
YOU = re.compile(r"\b(you|your|you're|youre|yourself|kamu|kalian|lo|lu|elo|anda|mu)\b", re.I)
STAKE = re.compile(r"\b(lose|lost|losing|waste|wasting|quit|fail|broke|cost|risk|before|stop|never|don'?t|mistake|"
                   r"rugi|buang|gagal|bangkrut|mahal|boros|sebelum|stop|jangan|berhenti|salah|nyesel|menyesal|kehilangan|telat|sia-sia)\b", re.I)
CURIOSITY = re.compile(r"\b(why|how|what|which|until|before|but|nobody|almost|except|reason|actually|secret|watch|wait|"
                       r"kenapa|gimana|bagaimana|apa|mana|sampai|sebelum|tapi|ternyata|gak ada yang|hampir|kecuali|alasan|rahasia|tonton|tunggu)\b", re.I)
CLOSED = re.compile(r"\b(because|so that|which means|karena|soalnya|makanya|sehingga|jadi intinya)\b", re.I)

def words(t):
    return re.findall(r"[a-z0-9'%$.\-]+", t.lower())

def specificity(t):
    w = words(t)
    if not w: return 0
    nums = len(CONCRETE.findall(t))
    vague = sum(1 for x in w if x in VAGUE)
    filler = sum(1 for x in w if x in FILLER)
    s = 34 + nums * 22 - vague * 16 - filler * 5
    s += min(18, 6 * sum(1 for x in t.split()[1:] if x[:1].isupper() or x.startswith("@")))
    return max(0, min(100, s))

def address(t):
    n = len(YOU.findall(t))
    first = 30 if YOU.search(" ".join(t.split()[:5])) else 0
    pov = 30 if re.match(r"^\s*pov\b", t, re.I) else 0
    return max(0, min(100, 26 + n * 20 + max(first, pov)))

def stakes(t):
    n = len(STAKE.findall(t))
    return max(0, min(100, 22 + n * 26 + (14 if CONCRETE.search(t) else 0)))

def curiosity(t):
    n = len(CURIOSITY.findall(t))
    q = 18 if t.strip().endswith("?") else 0
    closed = -20 if CLOSED.search(t) else 0
    gapword = 10 if re.search(r"\b(this|ini|itu|here'?s|ternyata|the one|satu)\b", t, re.I) else 0
    return max(0, min(100, 34 + n * 16 + q + closed + gapword))

def brevity(t):
    n = len(words(t))
    if n == 0: return 0
    if 5 <= n <= 16: base = 100
    elif n < 5: base = max(40, 100 - (5 - n) * 15)
    else: base = max(10, 100 - (n - 16) * 8)
    if GREETING.search(t): base -= 45   # greeting-first wastes the only seconds that count
    return max(0, base)

def search(t, kw):
    if not kw: return None
    head = " ".join(words(t)[:8])
    kws = [k for k in words(kw) if len(k) > 2]
    if not kws: return None
    hit = sum(1 for k in kws if k in head)
    anywhere = sum(1 for k in kws if k in " ".join(words(t)))
    return max(10, min(100, round(15 + 85 * hit / len(kws)) if hit else round(40 * anywhere / len(kws))))

def alignment(spoken, text):
    """Spoken vs on-screen text overlap of content words. Not identical is fine; unrelated is not."""
    stop = FILLER | {"the","a","an","and","or","to","of","in","on","is","it","this","that","yang","dan","di","ke","dari","itu","aku","gue","saya"}
    a = {w for w in words(spoken) if w not in stop and len(w) > 2}
    b = {w for w in words(text) if w not in stop and len(w) > 2}
    if not a or not b: return 0
    j = len(a & b) / len(a | b)
    return max(0, min(100, round(20 + j * 200)))

def classify(t):
    best, hits = None, 0
    for f in FORMULAS:
        n = sum(1 for p in f["match"] if re.search(p, t, re.I))
        if n > hits: best, hits = f, n
    return (best["name"] if best else "Unclassified"), hits

FIX = {
 "SPECIFICITY": "swap a hype word for a number, a price, a name or a timeframe",
 "ADDRESS": "say 'you'/'kamu' in the first five words, or open with POV:",
 "STAKES": "name what it costs them (money, time, face) to keep doing it the current way",
 "CURIOSITY": "cut the half of the line that answers itself (drop the 'because/karena' clause)",
 "BREVITY": "5-16 words, no greeting. Read it aloud: if it takes more than 3 seconds, cut",
 "SEARCH": "move the search phrase into the first 8 words, say it AND put it on screen",
 "ALIGNMENT": "make the on-screen text restate the spoken promise (same key nouns)",
}

def score(t, kw=None, text=None):
    parts = {"SPECIFICITY": specificity(t), "ADDRESS": address(t), "STAKES": stakes(t),
             "CURIOSITY": curiosity(t), "BREVITY": brevity(t)}
    s = search(t, kw)
    if s is not None: parts["SEARCH"] = s
    if text: parts["ALIGNMENT"] = alignment(t, text)
    vals = list(parts.values())
    verdict = round(0.65 * (sum(vals) / len(vals)) + 0.35 * min(vals))
    name, hits = classify(t + (" " + text if text else ""))
    return parts, verdict, name, hits

def band(v): return "STRONG" if v >= 68 else "WORKABLE" if v >= 52 else "WEAK"

def report(r):
    print(f"\n  {r['hook']}")
    if r.get("text"): print(f"  [on-screen] {r['text']}")
    print(f"  {'-' * min(72, max(20, len(r['hook'])))}")
    for k, v in r["properties"].items():
        print(f"    {k:<12} {v:3d}  {'#' * (v // 5)}")
    print(f"    {'VERDICT':<12} {r['verdict']:3d}  {r['band']}")
    m = r["matched"]
    print(f"    formula      {r['formula']}" + (f"  ({m} pattern{'s' if m != 1 else ''})" if m else "  (no formula matched - usually a summary, not a hook)"))
    low = min(r["properties"], key=r["properties"].get)
    print(f"    weakest      {low} - {FIX[low]}")
    if GREETING.search(r["hook"]):
        print("    warning      opens with a greeting/intro - cut it, TikTok decides in ~1.5s")

def main():
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    def opt(name):
        if name in a:
            i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
        return None
    kw, text, hook = opt("--keyword"), opt("--text"), opt("--hook")
    if hook: lines = [hook]
    elif a and os.path.exists(a[0]):
        lines = [l for l in open(a[0], encoding="utf-8").read().splitlines() if l.strip() and not l.startswith("#")]
    else:
        print(__doc__); sys.exit(1 if a else 0)
    out = []
    for t in lines:
        spoken, _, ost = t.partition(" || ")   # file lines may be "spoken || on-screen text"
        ost = ost.strip() or text
        parts, verdict, name, hits = score(spoken.strip(), kw, ost)
        out.append({"hook": spoken.strip(), "text": ost, "properties": parts, "verdict": verdict,
                    "band": band(verdict), "formula": name, "matched": hits})
    out.sort(key=lambda r: -r["verdict"])
    if as_json:
        print(json.dumps(out, indent=1, ensure_ascii=False)); return
    for r in out: report(r)
    if len(out) > 1:
        print(f"\n  winner: {out[0]['hook']}  ({out[0]['verdict']}, {out[0]['band']})\n")

if __name__ == "__main__":
    main()
