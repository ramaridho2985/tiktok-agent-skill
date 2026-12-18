---
name: tt-analytics
description: >-
  Read the user's TikTok Studio data and say what actually drives their views: per-video diagnostics
  (hold rate, share/save rate, follows per 1k views, For You share), top-vs-bottom quartile comparison,
  length/day/hour patterns, and a retention-curve reader that names the exact second viewers left and
  what was said there. Use for "analisis TikTok aku", "kenapa views turun", "views stuck di 200",
  TikTok Studio export, CSV/XLSX analytics, retention graph screenshots, "jam posting terbaik", or a
  monthly performance review.
---

# tt-analytics

Your own data beats any blog post about "the algorithm".

```bash
python3 analytics.py export.csv            # TikTok Studio export (EN or ID columns), CSV or XLSX
python3 analytics.py data.json             # fetch.py profile output: public numbers only (no watch time)
python3 retention.py --points "0:100,1:72,3:55,..." --srt video.srt
```

## Getting the data

- Desktop: tiktok.com → TikTok Studio → Analytics → **Export data** (CSV; covers up to the last 60 days).
  The Content tab is per-video; Overview is daily (both shapes are auto-detected).
- Per-video retention curve, traffic sources, "watched full video" and new followers are visible per post
  but not all are in the export: ask the user to screenshot the retention graph and read the points off it
  (≈ every second for the first 5 s, then every few seconds). Screenshots are fine - read them yourself.
- No Studio access? `fetch.py profile` gives public views/likes/comments/shares/saves - enough for outlier
  and share/save analysis, not for hold/retention. Say what's missing.
- Need ≥10 videos for patterns; ≥14 for weekday, ≥20 for hours. Below that, say it's anecdote.

## Reading it (in this order)

1. **Distribution or content?** If For You % is low across the board, the problem is eligibility/originality
   or the account is talking to nobody yet - check `references/platform-facts.md` §1/§5, run `tt-audit`.
   If FYP % is fine but views are low, it's the content's first seconds.
2. **Biggest separator** between top and bottom quartile (the script prints it). That's the lever.
   Note: For You % is usually a *consequence* of good early retention, not a cause - look one level down.
3. **Hold** (avg watch ÷ length) vs the user's own median, then vs the rough bands in the script header.
4. **Share and save rate**: the format that gets shared is the one to make a series of.
5. **Follows per 1k views**: which format turns viewers into followers (often not the most viewed one).
6. **Retention curve** for the 2-3 videos that matter: hook hold at 1s/3s, cliffs (with the line spoken
   there), slide, tail. Fix the first problem in that order.
7. Length/day/hour only after the above, and only with enough data. Never sell "the best time to post".

## Never

Invent benchmarks, claim a cause from a correlation in 15 videos, or blame a "shadowban" without a
specific mechanism.

## Hand back

The numbers that matter (table), the ONE lever, three concrete changes for the next 5 videos (with which
tt-* skill does each), and what to measure next time. End with: **gas eksekusi, atau mau dibedah lebih dalam?**
