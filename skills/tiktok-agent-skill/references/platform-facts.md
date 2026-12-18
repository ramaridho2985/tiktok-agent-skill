# TikTok platform facts (checked December 2026)

Every claim is tagged: **[TikTok]** = TikTok's own docs or newsroom. **[vendor]** = a study by a tool or
agency (real data, but their sample). **[creator]** = creator-reported patterns. **[myth]** = widely
repeated, unsupported. Platforms change; if a user's decision rests on one of these, re-check it.

## Contents
1. Ranking (For You)  2. Search  3. Length and format  4. Monetization  5. AI and originality
6. Commerce (TikTok Shop, Indonesia)  7. Posting API  8. Specs and safe zones  9. Myths

## 1. Ranking (For You)
- [TikTok] The feed ranks each video per viewer. Signal groups: user interactions (likes, shares,
  comments, follows, watching to the end, "Not interested"), video information (captions, sounds,
  hashtags), device/account settings (language, country - low weight). Strong signals beat weak ones:
  finishing a longer video counts more than sharing a country with the creator.
- [TikTok] Follower count is not a direct ranking factor. No numeric weights are published.
- [TikTok] Content can be "ineligible for For You" (e.g. engagement bait, unoriginal/low-quality,
  borderline content). Content Check Lite (2025) lets creators check eligibility before posting.
- [vendor, Metricool 2.3M posts, Jan-Feb 2026 vs 2025] Views per video fell ~31% while posting volume
  rose ~72% (more competition). For You drove ~73% of video views. ~96% of a post's reach arrived within
  10 days. Videos got ~5x the reach of images/carousels. Real questions in captions got ~26% more
  comments; asking for likes correlated with fewer interactions. Best window 18:00-21:00 local.
- [creator, widely reported 2026] Saves and shares matter more than likes. Rewatches/loops help. New
  videos are tested on a slice of existing followers first.
- [TikTok] US joint venture (Jan 2026): the US recommendation system is being retrained on US data.
  EU Commission preliminary findings (Nov 2026) against the For You feed under the DSA. Neither changes
  advice for Indonesian creators directly.

## 2. Search
- [TikTok] Search uses interactions, content information (captions, hashtags, sounds, on-screen text) and
  user info. [vendor/creator consensus] TikTok transcribes speech and reads on-screen text, so the
  target phrase should appear in: spoken words (first 3-5 s), on-screen text (first 3 s), caption line 1,
  and one hashtag. Mismatch between them is the most common SEO failure.
- Keyword sources: TikTok search autosuggest, "Others searched for" under videos, Creative Center
  Keyword Insights, Google autocomplete "site:tiktok.com".
- [TikTok, Feb 2026] Local Feed tab (travel, food, events, local businesses) - location tags matter for
  local businesses where available.

## 3. Length and format
- Uploads up to 60 min; in-app recording shorter. Photo Mode: up to 35 images.
- [creator] Rough completion bands: <15s 40-60%, 15-30s 30-40%, 30-60s 20-30%, 60s+ 5-20%.
- [vendor, Socialinsider 8M videos, brand accounts] Longer videos averaged more views (120-180s highest),
  0-30s had the highest engagement rate. Correlation, not cause.
- Carousels: [vendor] conflicting data. Metricool: videos ~5x reach of carousels. Other vendors: carousels
  get more saves/comments for small accounts. Treat carousels as a save/comment format for reference
  content, not a reach format. Test on your own account.

## 4. Monetization
- [TikTok] Creator Rewards Program: 18+, 10k followers, 100k views in last 30 days, eligible region,
  original videos of at least 1 minute (make them comfortably longer - 61 s+). Duets, Stitches, Photo
  Mode and paid promos are excluded. Pays per qualified For You views (RPM). Availability varies by
  country - check TikTok Studio; do not promise it to Indonesian users.
- [TikTok] TikTok Shop affiliate: commission on completed, non-returned orders. Open-plan commissions
  commonly 5-15% [vendor].
- Subscriptions, LIVE gifts, Creator Marketplace/TikTok One brand deals are separate systems.

## 5. AI content and originality
- [TikTok, Community Guidelines Edited Media & AIGC, effective Sep 2026] Realistic AI-generated or
  significantly AI-edited content showing people or scenes MUST be labeled (toggle, sticker or caption).
  Unlabeled content may be removed, restricted or auto-labeled. TikTok reads C2PA Content Credentials
  and tests invisible watermarking. AI content is allowed; misleading AI (fake endorsements, fake news,
  likeness of private people) is not.
- [TikTok] Crackdown on accounts mass-posting AI spam that crowds out original creators. Reposts,
  watermarked re-uploads from other apps and unedited clips of others' content are low-originality.

## 6. Commerce - Indonesia specifics
- TikTok Shop runs in Indonesia as "TikTok Shop by Tokopedia" (TikTok holds 75.01% of Tokopedia).
- [Tokopedia/TikTok, 2026] Affiliate video transactions +102% YoY in Ramadan 2026; affiliate LIVE +44%.
  Big promo dates: twin dates (10.10, 11.11, 12.12), Ramadan, Harbolnas.
- Regulation: Permendag No. 19/2026 and automatic PPh 22 collection on marketplaces (from 1 July 2026).
  Seller-side failed-delivery penalty up to Rp5.000 per shipment (from 1 June 2026).
- Health/beauty/food claims: products need BPOM registration; "menyembuhkan", "dijamin", "100% ampuh",
  before-after for medical results are high-risk claims.
- [TikTok, US policy] New affiliates under 5k followers have limits on shoppable LIVEs; eligibility rules
  differ by market - check Seller Center / Affiliate Center for Indonesia.

## 7. Content Posting API
- [TikTok] Two modes: Direct Post (scope video.publish) and Upload to inbox as draft (video.upload).
  Photos supported. Must query creator_info and use one of the returned privacy levels.
- [TikTok] Until the app passes the Content Posting API audit, Direct Post content is private
  (SELF_ONLY) and only ~5 users/24h can post through it. Per-creator daily cap (~15 posts/day, shared
  across all API clients). Commercial content toggles must be set honestly; branded content cannot be private.
- Watermarks/promotional overlays added by the app are against the sharing guidelines.

## 8. Specs and safe zones
- 1080x1920, 9:16. MP4/MOV. TikTok publishes no official pixel safe zone. Conservative composite:
  keep text/face/price inside x 60-930, y 150-1500 (y 150-1380 for Shop/ads). Right rail
  (buttons) roughly x>930 from y 650-1650; caption/username stack grows up from the bottom.
- [vendor] A large share of first views start with sound off - on-screen text in frame one is mandatory.

## 9. Myths (say so when a user repeats them)
- [myth] "Followers decide reach." TikTok says no.
- [myth] "Every video goes to exactly 200-500 people first" / "300-view jail" / points systems. Unconfirmed.
- [myth] "The first hour decides everything." Reach accrues over ~10 days.
- [myth] "Hashtags are dead." TikTok lists them as a signal. But #fyp/#foryou/#viral have no shown effect.
- [myth] "There's one best time to post." Studies disagree; use your own Studio "most active" data.
- [myth] "Shadowban." Ineligibility for FYP is real and has causes (bait, originality, guidelines);
  a hidden blanket penalty is not documented. Diagnose the specific cause.
- [myth] "AI videos are suppressed." Labeled AI is allowed; spammy/misleading AI is acted on.
- [myth] "Deleting and reposting a flop fixes it." Re-uploading duplicates can read as unoriginal.
