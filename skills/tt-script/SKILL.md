---
name: tt-script
description: >-
  Write a TikTok script from a raw idea: five hooks built on three channels (spoken line, on-screen
  text, first frame), scored with hookscore.py against 28 formulas, then a beat-by-beat script with
  re-hooks, on-screen directions and runtime. Use whenever the user wants a TikTok script, a hook,
  "bikinin hook", "naskah TikTok", "mau ngomong apa di video", an opening line, a voiceover, a
  faceless script, a 1-minute script for Creator Rewards, or is about to film and doesn't have the
  first 3 seconds yet. For selling a product use tt-shop; for slides use tt-carousel.
---

# tt-script

One idea into a TikTok people finish (and rewatch, save, share).

Tools in this folder (run them, show the output):

```bash
python3 hookscore.py --hook "spoken line" --text "on-screen text" --keyword "search phrase"
python3 hookscore.py hooks.txt --keyword "search phrase"     # lines: "spoken || on-screen text"
```

## Before writing

1. Read `~/.claude/tiktok/voice.md` and `niche.md` (see router rule 1). No voice file → ask for three of
   their videos or transcripts, or at least: who it's for, how they talk, face or faceless.
2. Pin down four things (ask only for what's missing): **the ONE viewer**, **the payoff** (what they get
   by the end), **format** (talking head / voiceover + b-roll / faceless text / POV skit / green screen /
   tutorial hands-only), **target length**. Length follows the idea: 15-35s for one sharp point, 45-90s
   for a how-to or story, 61s+ only if the user is in Creator Rewards (and then every second must earn
   its place - padding kills completion and the RPM).
3. Decide the **search phrase** (how a person would type this into TikTok search). It goes into the hook.
4. Never invent numbers, results or sources.

## Hooks: five, on three channels

A TikTok hook is the first 1-3 seconds and must work **muted** and **unmuted**. Write each hook as a set:

- **SAID**: the first spoken line, 5-16 words, no greeting, search phrase inside the first ~8 words.
- **SHOWN (on-screen text)**: max ~7 words, big, inside the safe zone, restates the promise (not a copy
  of the line, the same promise).
- **SEEN (frame one)**: what is physically in frame at 0.0s - the result, the problem, the product, a face
  mid-reaction, motion. Never a logo, a title card, or you settling into the chair.

Use five DIFFERENT formulas from [hooks.json](hooks.json) (28 formulas, EN+ID examples, failure modes).
Run all five through `hookscore.py` with `--keyword` and the on-screen text (`spoken || text` per line).
Keep the top two. Show both with scores and the weakest-property fix. Never hand over a single hook.
The score is about wording only - say so, and judge the first frame yourself.

## The script shape

| time | beat | job |
|---|---|---|
| 0-3s | HOOK | stop the thumb; confirm the topic; open a loop |
| 3-8s | PROOF/CONTEXT | why believe you / why it matters - one line, no backstory |
| body | BEATS | one idea per beat; a visual change every 2-4s; a **re-hook** every ~6-10s ("tapi yang paling penting...", "nomor 3 yang bikin beda") |
| end-3s | PAYOFF | deliver what the hook promised, explicitly |
| last | CTA or LOOP | ONE ask tied to the payoff (comment a specific answer / save for later / part 2), or a line that flows back into the first frame so it replays |

No intro, no "follow dulu" before the payoff (the classic mid-video cliff), no three CTAs.

## Hand back

- the two hooks (SAID / SHOWN / SEEN) with their score panels
- the script as a table: `time | SAID | ON SCREEN (text) | SHOT/VISUAL | sound/sfx`
- runtime estimate at ~2.8 words/sec (Indonesian conversational pace ~2.5-3.2; adjust to their voice)
- the search phrase and where it appears (said at Xs, on screen at Xs, caption line 1 → hand off to `tt-seo`)
- one line: which formula won and why it fits THIS idea
- if it's a series: the part-2 hook

## The gate

Nothing here publishes. End with the copyable script block and: **gas rekam, atau ada yang mau diubah?**
