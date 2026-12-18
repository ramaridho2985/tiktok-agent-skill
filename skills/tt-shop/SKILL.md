---
name: tt-shop
description: >-
  TikTok Shop and affiliate content that SELLS: product-in-3-seconds hooks, the hook-problem-demo-
  proof-CTA script, 3 hook variants per video body, product angle mining from reviews, claim
  compliance (BPOM, no cures/guarantees), commercial disclosure, and GPM/CVR/commission math with
  shopcalc.py. Use for "konten affiliate", "jualan di TikTok Shop", "keranjang kuning", "video jualan
  biar laku", seller videos, GMV, komisi, sample requests to brands, or why a video got views but no sales.
  For LIVE selling use tt-live.
---

# tt-shop

A Shop video has a job a normal TikTok doesn't: **tell the viewer what is being sold, fast.** A clever hook
that delays the product gets views and no orders.

```bash
python3 shopcalc.py batch videos.csv          # rank videos by GPM (what SELLS), not views
python3 shopcalc.py video --views 48000 --orders 132 --gmv 9850000 --commission 12 --returns 8
python3 shopcalc.py target --gmv-goal 50000000 --gpm 180000 --commission 10
```

## Before writing

Get: the product (link or name), price + promo, commission %, who buys it, the 3 strongest real selling
points, and whether the user has the product in hand (no product in hand = no demo = weak video).
**Mine angles from reviews**: read 1-3 star reviews (objections to pre-empt) and 5-star reviews (the words
buyers use - those become hooks). Never invent a review or a result.

## The script (15-45s)

| beat | time | content |
|---|---|---|
| HOOK | 0-3s | product visible or named + one of: problem, result, price/promo, persona/gift, comparison. On-screen text says what it is. |
| PROBLEM/CONTEXT | 3-8s | the situation it fixes, shown not told |
| DEMO | 8-25s | hands-on use, close-ups of the detail that matters (texture, size vs hand, before→after of a non-medical result) |
| PROOF | | your honest experience, a real review screenshot, a test, sold count shown in the app |
| CTA | last 3-5s | one action: "cek keranjang kuning" / "klik produknya di bawah" + reason now (real promo only) |

Film **one body, three hooks** of different types (problem / result-first / price or persona) and post
them as separate videos days apart - hooks are where Shop videos win or lose. Score hooks with
`../tt-script/hookscore.py`. Faceless works (hands, voiceover, product close-ups) if the demo is real.

## Compliance (non-negotiable)

- No medical/cure claims ("menyembuhkan", "hilangkan jerawat permanen", "turun 5 kg seminggu"); no
  "dijamin"/"100% ampuh"; no fake scarcity or fake original price; no fake before/after.
- Beauty, food, supplements: product should have BPOM; don't claim what the listing doesn't.
- Disclose: affiliate/paid content via TikTok's commercial content setting.
- Use only music cleared for commercial use. Run `../tt-seo/caption.py` (CLAIMS check) on every caption.

## Reading results

Judge by **GPM** (GMV per 1k views) and CVR, not views. The most-viewed video is often not the best seller -
re-shoot the seller's demo with the viewed one's hook/topic. Commission is paid on completed,
non-returned orders: high return rates = the video overpromised.

## Hand back

3 hooks (SAID/SHOWN/SEEN, scored), the body script table, shot list (with close-ups), caption via `tt-seo`,
compliance notes, and the numbers to track. End with: **gas rekam, atau ada yang mau diubah?**
