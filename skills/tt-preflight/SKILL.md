---
name: tt-preflight
description: >-
  Pre-post checklist for a finished TikTok: runs the hook scorer, caption/SEO linter, safe-zone check
  and file teardown, checks AI label, commercial disclosure, music rights, claims and specs, then gives
  one GO / FIX verdict. Use for "cek sebelum posting", "udah siap upload belum", "review video
  sebelum post", final QC, or right before tt-publish.
---

# tt-preflight

Five minutes here saves a dead post.

```bash
python3 ../tt-script/hookscore.py --hook "first spoken line" --text "on-screen hook" --keyword "phrase"
python3 ../tt-seo/caption.py --keyword "phrase" --caption-file caption.txt --text "on-screen" --spoken "first line"
python3 ../tt-edit/safezone.py --box "hook:x,y,w,h" --box "price:x,y,w,h" [--shop]
python3 ../tt-teardown/teardown.py final.mp4
```

## Checklist

| # | check | pass when |
|---|---|---|
| 1 | Hook | hookscore ≥ WORKABLE; frame one has motion/text/face, no logo or settling-in |
| 2 | Package | caption.py has no FAIL; phrase in 3 of 3 channels |
| 3 | Safe zone | every text/price/face box passes |
| 4 | File | 9:16 true 1080x1920, no silent lead-in, loudness ≈ -14 LUFS (not below -18), no other-app watermark |
| 5 | Payoff | the hook's promise is delivered and the CTA comes after it |
| 6 | AI label | realistic AI-generated/edited people or scenes → AI-generated label ON |
| 7 | Disclosure | paid partnership / affiliate / own-brand promo → commercial content setting ON |
| 8 | Claims | no cure/guarantee/income claims; Shop products match their listing; BPOM where relevant |
| 9 | Music | business account → Commercial Music Library or royalty-free only |
| 10 | Originality | own footage or properly transformed; not a re-upload |
| 11 | Length | if in Creator Rewards and meant to earn: ≥ 61s, and no padding |
| 12 | Cover | cover frame/text readable in the profile grid; search phrase on it |

## Verdict

**GO** (all pass) or **FIX** with the failing items in priority order and the exact change for each. Don't
pass a video with a FAIL on 6-9 - those are guideline risks, not style.

Then hand to `tt-publish` only if the user wants API posting. End with: **gas posting, atau ada yang mau diubah?**
