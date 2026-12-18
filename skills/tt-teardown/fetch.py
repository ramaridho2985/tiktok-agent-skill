#!/usr/bin/env python3
"""fetch.py - collect PUBLIC TikTok data into one normalized JSON shape, via yt-dlp.

Reads public pages only. Never logs in, never uses the user's cookies or credentials.

    python3 fetch.py video  <url>                 [--subs] [--out data.json]
    python3 fetch.py profile @handle|<url>        [--limit 30] [--out data.json]
    python3 fetch.py tag    <hashtag>             [--limit 30] [--out data.json]
    python3 fetch.py comments <url>               [--limit 200] [--out comments.json]
    python3 fetch.py normalize export.json        [--out data.json]   # yt-dlp dump, Apify export, or a list you built by hand
    python3 fetch.py download <url> [--dir media] # video file + subtitles, for teardown.py / deadair.py

Normalized record (every tool in this pack reads this):
  {"id","url","creator","caption","hashtags":[...],"views","likes","comments","shares","saves",
   "duration","upload_date","music","engagement_rate","share_rate","save_rate"}
Missing numbers stay null - nothing is estimated.

Requires yt-dlp:  pip install -U yt-dlp   (TikTok changes often; update before blaming the script.)
If TikTok blocks the profile/tag listing (it does, periodically), fall back to: Creative Center pages,
a URL list the user pastes, or an export from a third-party tool, then run `normalize`.
"""
import json, os, re, shutil, subprocess, sys

def ytdlp_cmd():
    if shutil.which("yt-dlp"): return ["yt-dlp"]
    try:
        import yt_dlp  # noqa: F401
        return [sys.executable, "-m", "yt_dlp"]
    except ImportError:
        sys.exit("yt-dlp is not installed. Run:  pip install -U yt-dlp   (or: pipx install yt-dlp)")

def run(args, timeout=600):
    p = subprocess.run(ytdlp_cmd() + args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if p.returncode != 0 and not p.stdout.strip():
        err = p.stderr.strip().splitlines()[-3:]
        sys.exit("yt-dlp failed:\n  " + "\n  ".join(err) + "\nTry: pip install -U yt-dlp. If it persists, TikTok is blocking this listing - use `normalize` on a manual/exported list.")
    return p.stdout

def num(*vals):
    for v in vals:
        if v is None: continue
        if isinstance(v, (int, float)): return int(v)
        s = str(v).strip().lower().replace(",", "")
        m = re.match(r"^([\d.]+)\s*([kmb]|rb|jt)?$", s)
        if m:
            mult = {"k": 1e3, "rb": 1e3, "m": 1e6, "jt": 1e6, "b": 1e9}.get(m.group(2), 1)
            return int(float(m.group(1)) * mult)
    return None

def tags_from(text):
    return sorted(set(t.lower() for t in re.findall(r"#([\w\u00C0-\u024F]+)", text or "")))

def norm(d):
    """Accepts yt-dlp info dicts, common scraper exports (Apify-style camelCase), or hand-built dicts."""
    st = d.get("stats") or d.get("statsV2") or {}
    author = d.get("author") or d.get("authorMeta") or {}
    music = d.get("music") or d.get("musicMeta") or {}
    caption = d.get("caption") or d.get("description") or d.get("desc") or d.get("text") or d.get("title") or ""
    r = {
        "id": str(d.get("id") or d.get("video_id") or ""),
        "url": d.get("webpage_url") or d.get("webVideoUrl") or d.get("url"),
        "creator": d.get("uploader") or d.get("channel") or (author.get("uniqueId") or author.get("name") if isinstance(author, dict) else None)
                   or (d.get("creator") if isinstance(d.get("creator"), str) else None),
        "caption": caption,
        "hashtags": d.get("hashtags") if isinstance(d.get("hashtags"), list) and d["hashtags"] and isinstance(d["hashtags"][0], str) else tags_from(caption),
        "views": num(d.get("views"), d.get("view_count"), d.get("playCount"), st.get("playCount")),
        "likes": num(d.get("likes"), d.get("like_count"), d.get("diggCount"), st.get("diggCount")),
        "comments": num(d.get("comments") if not isinstance(d.get("comments"), list) else None, d.get("comment_count"), d.get("commentCount"), st.get("commentCount")),
        "shares": num(d.get("shares"), d.get("repost_count"), d.get("shareCount"), st.get("shareCount")),
        "saves": num(d.get("saves"), d.get("save_count"), d.get("collectCount"), st.get("collectCount")),
        "duration": num(d.get("duration"), (d.get("videoMeta") or {}).get("duration")),
        "upload_date": d.get("upload_date") or d.get("createTimeISO") or d.get("timestamp") or d.get("createTime"),
        "music": d.get("track") or d.get("music_title") or (music.get("musicName") if isinstance(music, dict) else None) or (music.get("title") if isinstance(music, dict) else None),
    }
    v = r["views"]
    if v:
        eng = sum(x or 0 for x in (r["likes"], r["comments"], r["shares"], r["saves"]))
        r["engagement_rate"] = round(eng / v * 100, 2)
        r["share_rate"] = round((r["shares"] or 0) / v * 100, 3) if r["shares"] is not None else None
        r["save_rate"] = round((r["saves"] or 0) / v * 100, 3) if r["saves"] is not None else None
    else:
        r["engagement_rate"] = r["share_rate"] = r["save_rate"] = None
    return r

def dump_many(url, limit):
    out = run(["-J" if limit is None else "-j", "--ignore-errors", "--no-warnings", "--skip-download"]
              + ([] if limit is None else ["--playlist-end", str(limit)]) + [url])
    recs = []
    for line in out.splitlines():
        line = line.strip()
        if not line.startswith("{"): continue
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get("_type") == "playlist":
            recs += [norm(e) for e in d.get("entries") or [] if e]
        else:
            recs.append(norm(d))
    return recs

def save(obj, out):
    s = json.dumps(obj, indent=1, ensure_ascii=False)
    if out:
        open(out, "w", encoding="utf-8").write(s)
        n = len(obj) if isinstance(obj, list) else 1
        print(f"wrote {n} record(s) to {out}", file=sys.stderr)
    else:
        print(s)

def opt(a, name, default=None):
    if name in a:
        i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
    return default

def main():
    a = sys.argv[1:]
    if len(a) < 2:
        print(__doc__); sys.exit(0)
    out = opt(a, "--out"); limit = opt(a, "--limit"); d = opt(a, "--dir", "media")
    subs = "--subs" in a; a = [x for x in a if x != "--subs"]
    mode, target = a[0], a[1]
    if mode == "video":
        recs = dump_many(target, None)
        if subs:
            run(["--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", "all", "--convert-subs", "srt",
                 "-o", "%(id)s.%(ext)s", target])
            print("subtitles (if the video has any) saved as <id>.<lang>.srt", file=sys.stderr)
        save(recs[0] if len(recs) == 1 else recs, out)
    elif mode == "profile":
        h = target.lstrip("@")
        url = target if target.startswith("http") else f"https://www.tiktok.com/@{h}"
        save(dump_many(url, int(limit or 30)), out)
    elif mode == "tag":
        url = target if target.startswith("http") else f"https://www.tiktok.com/tag/{target.lstrip('#')}"
        save(dump_many(url, int(limit or 30)), out)
    elif mode == "comments":
        raw = run(["-J", "--skip-download", "--write-comments", "--extractor-args", f"tiktok:max_comments={limit or 200}", target])
        info = json.loads(raw)
        cm = [{"author": c.get("author"), "text": c.get("text"), "likes": c.get("like_count"),
               "is_reply": c.get("parent") not in (None, "root"), "timestamp": c.get("timestamp")} for c in info.get("comments") or []]
        save(cm, out)
    elif mode == "normalize":
        data = json.load(open(target, encoding="utf-8"))
        if isinstance(data, dict): data = data.get("entries") or data.get("items") or data.get("data") or [data]
        save([norm(x) for x in data if isinstance(x, dict)], out)
    elif mode == "download":
        os.makedirs(d, exist_ok=True)
        run(["-f", "mp4/best", "--write-subs", "--write-auto-subs", "--sub-langs", "all", "--convert-subs", "srt",
             "--write-info-json", "-o", os.path.join(d, "%(id)s.%(ext)s"), target], timeout=900)
        print(f"saved video, info.json and any subtitles into {d}/", file=sys.stderr)
    else:
        print(__doc__); sys.exit(1)

if __name__ == "__main__":
    main()
