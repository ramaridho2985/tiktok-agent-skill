---
name: tt-edit
description: >-
  Turn a TikTok recording's transcript into an edit decision list (lead-in, intro, pauses, filler,
  retakes, early CTAs) with timecodes and an importable EDL, then plan on-screen text, captions and
  b-roll and check that text/prices/faces stay out of TikTok's UI with safezone.py. Use for "edit
  video TikTok", "potong bagian yang gak perlu", CapCut editing plan, pacing fixes, jump cuts,
  subtitle placement, "teks ketutupan tombol", safe zone, or making a raw take postable.
---

# tt-edit

TikTok pacing is unforgiving: a pause that's fine on YouTube is a swipe here.

```bash
python3 deadair.py take.srt --target 45 --edl cuts.edl       # cut list + keep-list EDL for Premiere/Resolve
python3 safezone.py --box "hook:90,260,900,220" --box "price:640,1300,300,120" --shop --svg guide.svg
python3 ../tt-teardown/teardown.py take.mp4                    # pacing + loudness on the raw file
```

Transcript sources: CapCut auto-captions → export SRT; `whisper take.mp4 --language id --output_format srt`;
Premiere/Resolve transcription export.

## Edit passes (in this order)

1. **Cut to the hook.** First frame = first word of the hook (or the result shot). Delete lead-in,
   greetings, "jadi hari ini". `deadair.py` marks them INTRO/LEAD-IN.
2. **Tighten.** Remove gaps >0.5s, filler-only lines, retakes (keep the last, usually the best). Jump cuts
   are native on TikTok - don't hide them with fades.
3. **Move the CTA** after the payoff. `CTA-EARLY` flags are the most common mid-video cliff.
4. **Visual change every 2-4s**: punch-in (zoom 110-120% on alternating cuts), b-roll, screen recording,
   text pop, angle change. Mark these in the plan with timecodes.
5. **On-screen text**: hook text in frame one (≤7 words); keyword on screen in the first 3s; burned-in
   captions for the whole talk (many view muted) - 2-5 words per caption, high contrast, inside the safe
   zone. Run `safezone.py` on every text/price/face box. With `--shop`, the product anchor zone is reserved.
6. **Audio**: voice around -14 LUFS integrated, music 15-25 dB under voice, no silent lead-in. Business
   accounts: only Commercial Music Library / royalty-free sounds.
7. **Loop**: end on a frame/line that connects back to the opening if the format allows.
8. **Export**: 1080x1920, 30 fps (or native 60), H.264, high bitrate; upload the file, don't re-upload
   a watermarked download from another app.

## Hand back

The cut table (in / out / type / why), new runtime vs target (note: <60s forfeits Creator Rewards if they're
in it), an on-screen text + b-roll plan with timecodes, safe-zone results, and the EDL path if written.
End with: **gas export, atau ada yang mau diubah?**
