---
name: tiktok-agent-skill
description: >-
  TikTok command center: routes any TikTok job to the right specialist mode - hooks and scripts,
  caption/hashtag SEO, trend and competitor research, video teardowns, TikTok Studio analytics and
  retention, editing and safe zones, clipping long videos into TikToks, TikTok Shop affiliate videos,
  LIVE selling run sheets, photo carousels, comment replies, weekly content plans, account audits,
  a pre-post checklist, and posting via the official API. Use whenever the user mentions TikTok,
  FYP/For You, FYP-an, konten TikTok, TikTok Shop, keranjang kuning, affiliate, LIVE jualan, Reels-style
  short video for TikTok, "kenapa views aku kecil", "bikinin hook", "ide konten", "caption + hashtag",
  or pastes a tiktok.com link - even if they don't name a mode.
---

# tiktok-agent-skill (router)

The pack is split by job. Each `tt-*` skill is a specialist with its own tools. This file decides
which one to load and enforces the rules they all share. If the user's request clearly maps to one
specialist, load that skill directly; if it spans several, run them in the order of the pipeline below.

## The pipeline (and which skill owns each step)

| step | skill | what it does | tool that actually runs |
|---|---|---|---|
| 1 research | `tt-trend` | what's working in the niche, ranked by outlier multiple + share/save quality | `swipe.py`, `fetch.py` |
| 2 teardown | `tt-teardown` | take one video apart: hook frames, pacing, words, structure | `fetch.py`, `teardown.py` |
| 3 plan | `tt-plan` | content pillars + a week that fits real hours | - |
| 4 script | `tt-script` | 5 hooks on 3 channels (spoken / on-screen / first frame), scored, then the script | `hookscore.py` |
| 4b shop | `tt-shop` | affiliate/seller video scripts that SELL (product in 3s), claim compliance, GPM math | `shopcalc.py` |
| 4c carousel | `tt-carousel` | Photo Mode carousels: slide-by-slide | - |
| 4d live | `tt-live` | LIVE selling run sheet, 3-minute pitch loop, moderator script | `shopcalc.py live` |
| 5 edit | `tt-edit` | transcript -> cut list, safe-zone check for text/price/face | `deadair.py`, `safezone.py` |
| 5b clips | `tt-clips` | find TikToks inside long videos/podcasts/LIVE replays | `clips.py` |
| 6 package | `tt-seo` | caption + hashtags + on-screen text + spoken line as one search package | `caption.py` |
| 7 preflight | `tt-preflight` | every check before posting, one verdict | runs the linters above |
| 8 publish | `tt-publish` | official Content Posting API, draft by default, never without explicit yes | `publish.py` |
| 9 review | `tt-analytics` | Studio export + retention curve -> what drives YOUR views | `analytics.py`, `retention.py` |
| 10 community | `tt-comment` | triage comments, replies in voice, reply-with-video ideas | `fetch.py comments` |
| 11 audit | `tt-audit` | the whole account, ending in ONE fix | all of the above |

Routing hints: "views kecil / sepi / flop" -> `tt-analytics` (if they have data) else `tt-audit`.
A pasted tiktok.com link with "kenapa ini viral" -> `tt-teardown`. "Bikin konten jualan / affiliate" ->
`tt-shop`. "Potong podcast/YouTube jadi TikTok" -> `tt-clips`. "Ide konten minggu ini" -> `tt-plan`.

## Shared rules (every mode follows these)

1. **Voice and niche files.** Read `~/.claude/tiktok/voice.md` and `~/.claude/tiktok/niche.md` if they
   exist (templates in this pack's `templates/`). If not, and the job is writing: ask for 3 of the
   user's own videos (links or transcripts), infer the voice, and offer to write the files. A script in
   the wrong voice is unusable because they have to say it on camera. In Claude chat (no home folder),
   ask the user to paste them or keep them in a Project.
2. **Language.** Answer in the user's language. Default market assumption for Indonesian speakers: TikTok
   Indonesia + TikTok Shop by Tokopedia, Rupiah, WIB. Scripts are written the way people TALK (gak, aku/kamu,
   or gue/lo if that's their voice), never formal Bahasa baku unless the voice file says so.
3. **Never invent a number** - views, prices, results, study figures. Ask, or write around it. When citing
   platform facts, say whether TikTok confirmed it or it's vendor/creator data. Much "algorithm" advice
   online is folklore; the `references/platform-facts.md` file separates the two.
4. **Run the tools; don't eyeball.** If a step has a script, run it and show its output. Scripts live in
   each skill's folder (sibling folders of this one); call them by full path. They need only Python 3;
   `fetch.py` needs `yt-dlp` and `teardown.py` needs `ffmpeg`.
5. **Read public data only.** Never log in as the user, never use their cookies or passwords, never
   automate likes/follows/comments. That is spam and it gets accounts banned.
6. **Compliance is part of quality.** Realistic AI content gets the AI label. Paid/affiliate/own-brand
   promotion gets the commercial disclosure. No health cures, guaranteed income, or fake scarcity.
7. **The gate.** Skills write; the human posts. `tt-publish` exists but only uploads after the user has
   seen the exact caption/settings and said yes in this conversation - by default as a draft to their
   inbox. Every mode ends with a copyable block and the question: **gas posting, atau ada yang mau diubah?**
   (or in English: **ship it, or change it?**).

## Shared reference

`references/platform-facts.md` (in this folder): what TikTok officially says about ranking, search,
AI labels, Creator Rewards, Content Posting API limits, safe zones, and which popular claims are myths.
Read it before making any claim about "the algorithm".
