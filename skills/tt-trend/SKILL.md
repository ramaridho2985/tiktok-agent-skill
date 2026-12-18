---
name: tt-trend
description: >-
  Find what is actually working on TikTok in the user's niche right now and rank it by outlier
  multiple (views vs the creator's own median) plus share-rate and save-rate quality, then turn it into
  ideas the user can film this week. Use for "lagi trend apa", "ide konten dari kompetitor", competitor
  research, trending sounds/hashtags, "kenapa video ini viral" across many videos, swipe files, niche
  research, Creative Center trends, or validating an idea before filming.
---

# tt-trend

Raw views rank account size. This ranks **ideas**.

```bash
python3 ../tt-teardown/fetch.py profile @handle --limit 30 --out a.json      # per competitor
python3 ../tt-teardown/fetch.py tag skincareberminyak --limit 40 --out t.json
python3 swipe.py a.json --min 2.0              # creator mode: needs >= 4 videos per creator
python3 swipe.py t.json --mode set             # hashtag/search pulls
```

(Merge several profile files into one JSON list before running swipe to compare creators together.)

## Collecting

- Ask for 3-8 competitor/peer accounts the user respects - same niche, similar or slightly bigger size.
  Big celebrity accounts teach nothing repeatable.
- `fetch.py` uses yt-dlp on public pages. TikTok blocks listings from time to time; if it fails, use
  (in this order) a list of URLs the user pastes → `fetch.py video` per URL; an export from a tool they
  already use (Kalodata/FastMoss/Apify etc.) → `fetch.py normalize`; or manual entry in the same shape.
- **Trends, not just competitors**: TikTok Creative Center → Trends (hashtags, songs, creators, videos by
  country = Indonesia, by industry, 7/30/120 days) and Top Ads. "Songs approved for business use" matter
  for brand/business accounts - commercial accounts can't use most mainstream music.
- Read only. Never log in, never use the user's session.

## Reading the result

- **multiple** = the signal. ≥3x is a real outlier for that creator.
- **quality**: `deep` (high share AND save percentile) = the idea itself travels; `shallow` = one lucky
  push, don't copy it.
- **formula** is a label for the caption wording, not the reason it worked. Say so.
- Trend lifecycle: a sound/format is worth jumping on while it is rising (Creative Center trendline going
  up, few big accounts on it yet). Past the peak, use the FORMAT with the user's own angle, not the sound.

## Hand back

1. Top 5 outliers: multiple, quality, formula, link, and the ONE structural thing they share.
2. For each of the top 3: what the user would make **in their voice, with what they have, this week** -
   a working title + hook (send to `tt-script` for scoring).
3. Trending sounds/hashtags worth using (and whether they're business-safe).
4. One line on what NOT to copy and why.

End with: **gas bikin yang mana?**
