#!/usr/bin/env python3
"""caption.py - lint a TikTok caption + hashtags + on-screen text + spoken hook as ONE search package.

TikTok search reads four places: the caption, the on-screen text (OCR), the spoken words (speech-to-text)
and hashtags. The single most common SEO failure is that the four disagree. This checks they agree on
the target phrase, that the phrase is front-loaded, and that the caption isn't doing things that cost reach.

    python3 caption.py --keyword "resep ayam geprek" --caption "Resep ayam geprek 15 menit ..." \
        --text "AYAM GEPREK 15 MENIT" --spoken "Resep ayam geprek yang cuma 15 menit"
    python3 caption.py --keyword "..." --caption-file cap.txt --json

Checks (each PASS/WARN/FAIL with the fix):
  FRONT      keyword inside the first ~60 characters of the caption (what shows before "more")
  CHANNELS   keyword present in caption / on-screen text / spoken line (3 of 3 is the goal)
  HASHTAGS   3-6 tags; specific beats generic; #fyp/#foryou/#viral add nothing measurable
  LENGTH     caption length band; very long captions bury the keyword, very short ones say nothing
  BAIT       engagement bait ("like if", "comment yes", "tag 3 friends") - TikTok demotes it as low-quality
  ASK        one real question the viewer can answer drives comments; asking for likes correlates with fewer
  CLAIMS     income/health/"guaranteed" claims that break Community Guidelines or Shop rules
  CASE       ALL CAPS caption, emoji walls
"""
import json, re, sys

GENERIC = {"fyp", "foryou", "foryoupage", "fypシ", "fypシ゚viral", "viral", "trending", "xyzbca", "fy", "fypage", "tiktok",
           "explore", "explorepage", "foryourpage", "masukberanda", "berandafyp", "fypdong", "fypp", "fyppppppppppppppppppppppp"}
BAIT = re.compile(r"\b(like if|like kalau|like jika|comment (yes|ya|1)|komen (ya|1|amin)|tag (\d|three|tiga|teman|temen)|share (this|ini) (to|ke) \d|"
                  r"follow for part 2|follow buat part 2|double tap|ketik (amin|ya|1)|spam (komen|like))\b", re.I)
LIKE_ASK = re.compile(r"\b(like (this|video|ya)|smash (the )?like|jangan lupa like|minta like)\b", re.I)
CLAIMS = re.compile(r"\b(guaranteed|dijamin|pasti (kaya|sukses|cuan|sembuh)|100% (works|ampuh|berhasil)|cure[sd]?|menyembuhkan|sembuh total|"
                    r"get rich|cepat kaya|passive income \d|penghasilan \d+ ?(juta|jt) (per|sehari|seminggu)|lose \d+ ?kg in|turun \d+ ?kg dalam|"
                    r"tanpa efek samping|no side effects|bpom palsu|permanent results|hasil permanen)\b", re.I)

def words(t): return re.findall(r"[a-z0-9\u00C0-\u024F]+", (t or "").lower())

def has_kw(text, kw):
    tw, kws = " ".join(words(text)), [k for k in words(kw) if len(k) > 2]
    if not kws: return 0.0
    if " ".join(words(kw)) in tw: return 1.0
    return sum(1 for k in kws if k in tw) / len(kws)

def main():
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    def opt(n):
        if n in a:
            i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
    kw, cap, text, spoken, capf = opt("--keyword"), opt("--caption") or "", opt("--text"), opt("--spoken"), opt("--caption-file")
    if capf: cap = open(capf, encoding="utf-8").read()
    as_json = "--json" in a
    tags = re.findall(r"#([\w\u00C0-\u024F゚シ]+)", cap)
    body = re.sub(r"#[\w\u00C0-\u024F゚シ]+", "", cap).strip()
    R = []
    def add(check, status, msg): R.append({"check": check, "status": status, "msg": msg})

    if kw:
        head = body[:60]
        f = has_kw(head, kw)
        add("FRONT", "PASS" if f >= 0.99 else "WARN" if f >= 0.5 else "FAIL",
            "keyword is in the first 60 chars" if f >= 0.99 else f"put '{kw}' in the first line, written the way people type it in search")
        ch = {"caption": has_kw(body, kw)}
        if text is not None: ch["on-screen"] = has_kw(text, kw)
        if spoken is not None: ch["spoken"] = has_kw(spoken, kw)
        missing = [k for k, v in ch.items() if v < 0.67]
        add("CHANNELS", "PASS" if not missing else "WARN" if len(missing) == 1 else "FAIL",
            f"keyword in {len(ch) - len(missing)}/{len(ch)} channels" + (f" - missing from: {', '.join(missing)}" if missing else ""))
        if text is None or spoken is None:
            add("CHANNELS", "WARN", "pass --text (on-screen) and --spoken (first line) to check all channels; TikTok reads both")
    else:
        add("FRONT", "WARN", "no --keyword given: decide the ONE search phrase this video should rank for first (see tt-seo)")

    gen = [t for t in tags if t.lower() in GENERIC]; spec = [t for t in tags if t.lower() not in GENERIC]
    if not tags: add("HASHTAGS", "WARN", "no hashtags: add 3-5 specific ones (topic, niche community, format)")
    elif len(tags) > 8: add("HASHTAGS", "FAIL", f"{len(tags)} hashtags reads as spam and dilutes topic signal - keep 3-6")
    elif len(spec) < 2: add("HASHTAGS", "WARN", "mostly generic tags - swap for niche ones (e.g. #skincareberminyak over #fyp)")
    else: add("HASHTAGS", "PASS", f"{len(tags)} tags, {len(spec)} specific")
    if gen: add("HASHTAGS", "WARN", f"{' '.join('#' + g for g in gen)}: no documented effect; they only take space")
    if kw and tags and not any(has_kw(t, kw) > 0.4 for t in tags):
        add("HASHTAGS", "WARN", "no hashtag carries the keyword - add one that does")

    n = len(body)
    if n < 25: add("LENGTH", "WARN", f"{n} chars - too thin to tell search what this is; write one keyword sentence")
    elif n > 600: add("LENGTH", "WARN", f"{n} chars - fine for story/value captions, but make sure line 1 alone does the SEO job")
    else: add("LENGTH", "PASS", f"{n} chars")
    if BAIT.search(cap): add("BAIT", "FAIL", f"engagement bait ('{BAIT.search(cap).group(0)}') is listed by TikTok as ineligible-for-FYP behavior - cut it")
    else: add("BAIT", "PASS", "no engagement bait")
    if LIKE_ASK.search(cap): add("ASK", "WARN", "asking for likes correlates with FEWER interactions - ask a real question instead")
    elif "?" in body: add("ASK", "PASS", "has a question")
    else: add("ASK", "WARN", "no question: end with one specific question viewers can answer in 3 words")
    m = CLAIMS.search(cap + " " + (text or "") + " " + (spoken or ""))
    if m: add("CLAIMS", "FAIL", f"risky claim '{m.group(0)}' - unverifiable income/health/guarantee claims get removed or Shop-flagged")
    letters = [c for c in body if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.7 and len(letters) > 20: add("CASE", "WARN", "ALL CAPS caption reads as shouting; keep caps for on-screen text")
    emo = len(re.findall(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", cap))
    if emo > 8: add("CASE", "WARN", f"{emo} emoji - they push the keyword out of the visible first line")

    score = sum({"PASS": 1, "WARN": 0.5, "FAIL": 0}[r["status"]] for r in R) / len(R)
    if as_json:
        print(json.dumps({"score": round(score * 100), "results": R, "hashtags": tags}, indent=1, ensure_ascii=False)); return
    for r in R: print(f"  {r['status']:<5} {r['check']:<9} {r['msg']}")
    print(f"\n  package score {round(score * 100)}/100  ({sum(r['status'] == 'FAIL' for r in R)} fail, {sum(r['status'] == 'WARN' for r in R)} warn)")

if __name__ == "__main__":
    main()
