---
name: tt-live
description: >-
  Plan and script a TikTok LIVE - especially LIVE selling on TikTok Shop: run sheet by minute, the
  3-minute pitch loop the host repeats for new arrivals, product sequencing (hook item, hero, bundle,
  encore), opening lines that hold the room, moderator/co-host scripts, objection answers, flash-deal
  timing, pre-LIVE teaser videos, and post-LIVE analysis with shopcalc.py. Use for "live jualan",
  "script live TikTok", "host live", "rundown live", LIVE shopping, GMV per jam, or a LIVE that had
  viewers but no checkout.
---

# tt-live

A LIVE room is a doorway: most viewers arrive mid-stream and leave within a minute. The host sells to
**whoever just walked in**, again and again.

```bash
python3 ../tt-shop/shopcalc.py live --viewers 3200 --avg-watch-s 75 --orders 61 --gmv 7400000 --minutes 120
```

## Inputs to ask for

Products (price, stock, commission/margin, best selling points), length of the session, host + moderator,
promo mechanics available (flash sale, vouchers, bundles, giveaway rules), account eligibility for shoppable
LIVE in their market, and the last LIVE's numbers if any.

## The run sheet

- **Pre-LIVE (same day)**: 1-2 teaser videos ("jam 8 malam aku live, ada harga khusus buat X") + LIVE event
  scheduled so followers get notified. Consistent time slot week to week.
- **0-5 min warm-up**: room builds; interact, name-check arrivals, tease the deal of the hour. No hard sell yet.
- **Product blocks of ~5-10 min each**: hook item (cheap/high-appeal, pulls the room) → hero product →
  bundle/upsell → next product. Pin the product being talked about.
- **The 3-minute loop** (repeat inside every block):
  1. re-hook line for newcomers ("yang baru masuk, ini lagi bahas...") 2. problem it solves 3. demo close to
  camera 4. proof (review, sold count) 5. offer + reason now 6. exact checkout instruction ("klik keranjang
  kuning, nomor 3") 7. answer one comment by name.
- **Flash moments**: real limited-quantity deals at planned times to lift CVR; announce them before they start.
- **Encore (last 10 min)**: recap best sellers, last call, tease next LIVE.

## Roles

Host sells and demos; moderator answers sizing/shipping/ingredient questions in chat, pins products,
tells the host which item is moving. Give the moderator a FAQ sheet built from the product's reviews.

## Rules

Real prices and real stock only; giveaways must follow TikTok's LIVE rules and local law; no begging for
gifts; no health claims; disclose paid partnerships. Clip the best demos from the replay afterwards (`tt-clips`)
- they become next week's Shop videos.

## Hand back

Run sheet table (minute / segment / product / host lines / moderator task), the 3-minute loop script per
product, 5 opening lines, objection→answer list, teaser video script, and the KPIs to read afterwards
(avg watch, CVR, GMV/hour, GPM per 1k viewers). End with: **gas live, atau ada yang mau diubah?**
