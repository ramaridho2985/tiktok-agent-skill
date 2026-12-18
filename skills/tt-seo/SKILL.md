---
name: tt-seo
description: >-
  TikTok search packaging: pick the one search phrase a video should rank for, then write the caption,
  3-6 hashtags, on-screen text and spoken first line as a single package, linted with caption.py
  (front-loading, channel agreement, hashtag hygiene, engagement bait, risky claims). Use for "caption
  TikTok", "hashtag apa", "biar masuk FYP / pencarian", TikTok SEO, keyword research on TikTok, profile
  bio/name optimization, or when a video gets views from For You but none from search.
---

# tt-seo

TikTok search reads four places: **caption, on-screen text (OCR), speech (transcription), hashtags**.
Rank by making all four say the same phrase - the way people actually type it.

```bash
python3 caption.py --keyword "phrase" --caption "..." --text "on-screen" --spoken "first line"
```

## Step 1 - choose ONE search phrase

Sources, in order of trust (ask the user to check the ones you can't reach):
1. TikTok search bar autosuggest for the topic (type the seed, read the dropdown).
2. "Others searched for" / related searches under top videos for the seed.
3. TikTok Creative Center → Keyword Insights (ads data, still a good signal of demand).
4. Comments under top videos - the questions people ask are queries.
5. Google autocomplete with "tiktok" appended.

Prefer specific, intent-carrying phrases ("skincare untuk kulit berminyak dan jerawat" over "skincare").
For Indonesian, keep the colloquial spelling people type ("gimana cara", "murah meriah", "buat pemula").

## Step 2 - the package

- **Spoken**: phrase (or a natural variant) inside the first 3-5 seconds.
- **On-screen text**: phrase, big, in the first 3 seconds, inside the safe zone.
- **Caption line 1**: starts like the answer to the query - phrase in the first ~60 characters, no emoji
  in front of it. Then 1-2 lines of value/context. End with one real question viewers can answer in a few words.
- **Hashtags**: 3-6. One carries the phrase, 1-2 niche community tags (#BeautyTok-style, #jualanonline),
  one format/topic tag. #fyp/#foryou/#viral have no shown effect - they only take space.
- **Cover text** (for profile grid and search results): the phrase in 2-5 words.
- **Profile**: name field + bio state what the account is about in searchable words.

Then run `caption.py` and fix every FAIL. WARNs are judgment calls - explain them.

## Never

Engagement bait ("like kalau setuju", "komen 1", "tag 3 teman") - TikTok treats it as low-quality and can
make the video ineligible for For You. Keyword stuffing that makes the caption unreadable. Unverifiable
income/health claims.

## Hand back

The phrase (and 2 alternates), the copyable caption with hashtags, the on-screen text, the spoken line,
the cover text, and the `caption.py` result. End with: **gas posting, atau ada yang mau diubah?**
