---
name: tt-teardown
description: >-
  Take one TikTok video apart, frame by frame and second by second: hook frames, pacing (cuts per
  second), audio loudness, words spoken in the first 3 seconds, structure, loop, and the share/save
  trigger - then say what to steal and what not to. Use when the user pastes a tiktok.com link or a
  video file and asks "kenapa ini viral", "bedah video ini", "analyze this TikTok", "kenapa video aku
  flop", reverse-engineer a competitor video, or wants a teardown before remaking a format.
---

# tt-teardown

Evidence first, opinions second.

```bash
python3 fetch.py video <url> --subs --out meta.json        # public numbers + caption + auto-captions if any
python3 fetch.py download <url> --dir media                 # mp4 + subtitles (needs yt-dlp)
python3 teardown.py media/<id>.mp4 --srt media/<id>.id.srt  # frames, pacing, loudness, hook words
```

`fetch.py` needs `pip install -U "yt-dlp[default,curl-cffi]"` (curl-cffi lets yt-dlp impersonate a
browser, which TikTok increasingly requires). `teardown.py` needs ffmpeg. No subtitles? Transcribe with
whisper (`pip install openai-whisper`, `whisper video.mp4 --language id --output_format srt`) or ask
the user to paste CapCut auto-captions. If downloading is blocked, the user can save the video and give
you the file - teardown works on any local file.

**Look at the hook frames and contact sheet** (open the JPGs). The numbers can't see faces, text or motion.

## The teardown frame (fill every row)

| layer | question | evidence |
|---|---|---|
| SCROLL-STOP (0-1s) | What does a MUTED viewer see in frame one? Motion? Text? Face? | hook_0.0s / 0.5s frames, first_cut_at |
| HOLD (1-3s) | What loop opens? Which formula (tt-script/hooks.json)? Do SAID/SHOWN/SEEN agree? | hook_words, frames, on-screen text |
| PACING | Avg shot length, longest dead shot, re-hooks in the body | cuts, avg_shot_s, longest_shot_s |
| PAYOFF | Is the hook's promise delivered, and when? | transcript |
| LOOP | Does the end flow back into the start (rewatch)? | last vs first frame |
| CURRENCY | Why would someone SHARE or SAVE it? (identity, utility, emotion, "this is so you") | share_rate / save_rate |
| PACKAGE | caption, hashtags, sound, cover text, search phrase | meta.json |
| AUDIO | loudness, lead-in silence, trending/original sound | loudness_lufs, music |

Then: what is **transferable** (structure, hook type, pacing, payoff timing) vs **non-transferable**
(the creator's face/following, a celebrity sound moment, luck). If the user's own video is being torn
down, compare against one of their outliers and name the single biggest difference.

## Never

Re-upload or stitch someone's video without permission/credit, copy a script verbatim, or claim to know
why something went viral - you can show what it did, not prove why.

## Hand back

The filled table, 3 things to steal, 1 thing not to copy, and a remake brief in the user's niche (send
the hook to `tt-script`). End with: **gas remake, atau ada yang mau dibedah lagi?**
