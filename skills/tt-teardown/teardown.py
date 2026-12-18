#!/usr/bin/env python3
"""teardown.py - measure a TikTok video file so the teardown is built on evidence, not vibes.

Needs ffmpeg/ffprobe on PATH. Works on any local video (yours, or one saved with fetch.py download).

    python3 teardown.py video.mp4                       # summary + hook frames + contact sheet
    python3 teardown.py video.mp4 --srt video.id.srt    # adds the words spoken in the hook window
    python3 teardown.py video.mp4 --out td/ --json

Produces in --out (default: ./teardown_<name>/):
  hook_0.0s.jpg ... hook_3.0s.jpg   frames at 0, 0.5, 1, 1.5, 2, 3 s - LOOK at these: what does a muted viewer see?
  sheet.jpg                          contact sheet, one frame every ~N seconds across the whole video
  teardown.json                      the numbers below
Numbers:
  duration, resolution, aspect (is it true 9:16?), fps
  cuts (scene changes) total, cuts in first 3s, average shot length  -> pacing
  first_cut_at     seconds until the first visual change (motion in frame one matters)
  loudness         integrated LUFS (TikTok normalizes around -14; much quieter sounds weak on phones)
  silence_lead     seconds of silence before the first sound
  hook_words       transcript text inside the first 3 seconds (with --srt)
"""
import json, os, re, shutil, subprocess, sys

def need(x):
    if not shutil.which(x): sys.exit(f"{x} not found. Install ffmpeg (https://ffmpeg.org) and make sure {x} is on PATH.")

def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def probe(v):
    p = sh(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", v])
    d = json.loads(p.stdout or "{}")
    vs = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    fr = vs.get("avg_frame_rate", "0/1").split("/")
    return {"duration": round(float(d.get("format", {}).get("duration", 0)), 2), "width": vs.get("width"), "height": vs.get("height"),
            "fps": round(int(fr[0]) / int(fr[1]), 2) if len(fr) == 2 and int(fr[1]) else None,
            "has_audio": any(s.get("codec_type") == "audio" for s in d.get("streams", []))}

def scenes(v, thr=0.3):
    p = sh(["ffmpeg", "-hide_banner", "-i", v, "-vf", f"select='gt(scene,{thr})',showinfo", "-an", "-f", "null", "-"])
    return [round(float(x), 2) for x in re.findall(r"pts_time:([\d.]+)", p.stderr)]

def loudness(v):
    p = sh(["ffmpeg", "-hide_banner", "-i", v, "-af", "ebur128", "-vn", "-f", "null", "-"])
    m = re.findall(r"I:\s*(-?[\d.]+) LUFS", p.stderr)
    return float(m[-1]) if m else None

def silence_lead(v):
    p = sh(["ffmpeg", "-hide_banner", "-i", v, "-af", "silencedetect=n=-40dB:d=0.2", "-vn", "-f", "null", "-"])
    st = re.findall(r"silence_start: (-?[\d.]+)", p.stderr); en = re.findall(r"silence_end: ([\d.]+)", p.stderr)
    if st and float(st[0]) <= 0.05 and en: return round(float(en[0]), 2)
    return 0.0

def frames(v, out, dur):
    ts = [t for t in (0.0, 0.5, 1.0, 1.5, 2.0, 3.0) if t < dur]
    paths = []
    for t in ts:
        p = os.path.join(out, f"hook_{t:.1f}s.jpg")
        sh(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", str(t), "-i", v, "-frames:v", "1", "-vf", "scale=360:-2", "-q:v", "4", p])
        if os.path.exists(p): paths.append(p)
    n = 12; step = max(dur / n, 0.5)
    sheet = os.path.join(out, "sheet.jpg")
    sh(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", v, "-vf",
        f"fps=1/{step:.3f},scale=240:-2,tile=6x2:padding=4:color=white", "-frames:v", "1", "-q:v", "4", sheet])
    return paths, (sheet if os.path.exists(sheet) else None), round(step, 2)

def hook_words(srt, upto=3.0):
    txt = open(srt, encoding="utf-8-sig", errors="replace").read(); words = []
    for blk in re.split(r"\n\s*\n", txt):
        m = re.search(r"(?:(\d+):)?(\d+):(\d+)[,.](\d+)\s*-->", blk)
        if not m: continue
        g = [int(x) if x else 0 for x in m.groups()]
        if g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000 <= upto:
            ls = blk.splitlines(); i = next(k for k, l in enumerate(ls) if "-->" in l); words.append(" ".join(ls[i + 1:]).strip())
    return " ".join(words)

def main():
    a = sys.argv[1:]
    if not a or not os.path.exists(a[0]): print(__doc__); sys.exit(0)
    need("ffmpeg"); need("ffprobe")
    def opt(n):
        if n in a:
            i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
    srt, out = opt("--srt"), opt("--out")
    v = a[0]; out = out or f"teardown_{os.path.splitext(os.path.basename(v))[0]}"
    os.makedirs(out, exist_ok=True)
    info = probe(v); dur = info["duration"] or 0.01
    cuts = scenes(v)
    shots = [0.0] + cuts + [dur]
    res = dict(info)
    res["aspect"] = f"{info['width']}x{info['height']}" + (" (9:16 ok)" if info["width"] and info["height"] and abs(info["height"] / info["width"] - 16 / 9) < 0.03 else " (NOT 9:16 - black bars or crop on TikTok)")
    res.update({"cuts": len(cuts), "cuts_first_3s": sum(1 for c in cuts if c <= 3), "first_cut_at": cuts[0] if cuts else None,
                "avg_shot_s": round(dur / (len(cuts) + 1), 2), "longest_shot_s": round(max(b - a for a, b in zip(shots, shots[1:])), 2),
                "cut_times": cuts[:60]})
    if info["has_audio"]:
        res["loudness_lufs"] = loudness(v); res["silence_lead_s"] = silence_lead(v)
    if srt: res["hook_words"] = hook_words(srt)
    hf, sheet, step = frames(v, out, dur)
    res["hook_frames"] = hf; res["contact_sheet"] = sheet; res["sheet_step_s"] = step
    json.dump(res, open(os.path.join(out, "teardown.json"), "w"), indent=1, ensure_ascii=False)
    if "--json" in a:
        print(json.dumps(res, indent=1, ensure_ascii=False)); return
    print(f"\n  {os.path.basename(v)}  {dur}s  {res['aspect']}  {info['fps']}fps")
    print(f"  pacing     {res['cuts']} cuts, avg shot {res['avg_shot_s']}s, longest {res['longest_shot_s']}s, {res['cuts_first_3s']} cut(s) in first 3s"
          + (f", first change at {res['first_cut_at']}s" if cuts else ", NO visual change detected"))
    if info["has_audio"]:
        L = res.get("loudness_lufs")
        print(f"  audio      {L} LUFS" + ("  (quiet - raise to ~-14)" if L is not None and L < -18 else "") + (f", {res['silence_lead_s']}s silent lead-in - trim it" if res.get("silence_lead_s", 0) > 0.25 else ""))
    else:
        print("  audio      NONE - a silent TikTok loses the sound-on audience and sound-based discovery")
    if srt: print(f"  hook words \"{res['hook_words']}\"")
    print(f"  frames     {len(hf)} hook frames + contact sheet every {step}s -> {out}/  (open and look at them)\n")

if __name__ == "__main__":
    main()
