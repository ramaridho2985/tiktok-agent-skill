---
name: tt-clips
description: >-
  Find the TikToks already hiding inside long content - YouTube videos, podcasts, webinars, LIVE
  replays, Zoom recordings - rank self-contained segments with clips.py, write a new first line and
  on-screen hook for each, and give exact cut commands and a 9:16 reframing plan. Use for "potong
  podcast jadi TikTok", "repurpose video YouTube", clipping, highlights, "bikin 10 konten dari 1 video",
  turning a LIVE replay into shoppable clips, or making 61s+ clips for Creator Rewards.
---

# tt-clips

One long recording → a week of TikToks. The win is not finding segments; it's **rewriting their first line**.

```bash
python3 clips.py long.srt --top 10                 # 20-75s candidates
python3 clips.py long.srt --rewards --top 6        # >= 61s, Creator Rewards eligible
```

Transcript: YouTube auto-captions (`yt-dlp --write-auto-subs --sub-langs id,en --skip-download --convert-subs srt <url>`),
whisper, or the platform's export. Rights: only clip content the user owns or has permission to use.

## For each candidate

1. Check it is truly standalone: no "seperti tadi", no unexplained "dia", ends on a complete thought.
2. If tagged **NEEDS NEW HOOK**: write a new SAID line (record a 3s pickup or use a text-only hook with
   the original audio starting under it) plus SHOWN text. Score with `../tt-script/hookscore.py`.
3. Trim the first 1-2 seconds of every segment - talk usually warms up.
4. Reframe: center crop `crop=ih*9/16:ih` for a centered speaker; for two speakers, split-screen
   (two 1080x960 halves) or cut to whoever talks; screen shares need a zoom/crop on the relevant area.
5. Burn captions (most clip views are muted), add the hook text in frame one, check `../tt-edit/safezone.py`.
6. Package each with `tt-seo` (one search phrase per clip, not the same one for all).

## Hand back

A table: `# | in | out | length | new hook (SAID / SHOWN) | search phrase | why it stands alone`, the ffmpeg
cut commands, and a posting order (strongest first, spaced across the week). End with: **gas potong, atau ada yang mau diganti?**
