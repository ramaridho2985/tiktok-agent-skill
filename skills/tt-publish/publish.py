#!/usr/bin/env python3
"""publish.py - send a finished video to the user's OWN TikTok account through the official Content Posting API.

Nothing here runs without the user's own developer app + OAuth token, and nothing posts without --confirm.
Default mode is DRAFT (inbox upload): the video lands in the TikTok app's inbox and the human taps Post.

    export TIKTOK_ACCESS_TOKEN=act.xxxxx        # the user's own token (scope video.upload or video.publish). Never paste it in chat.

    python3 publish.py creator                              # who is connected + allowed privacy levels (Direct Post)
    python3 publish.py draft  video.mp4                     # dry run: shows exactly what would be sent
    python3 publish.py draft  video.mp4 --confirm           # upload to the creator's TikTok inbox as a draft
    python3 publish.py direct video.mp4 --title "caption #tag" --privacy SELF_ONLY [--no-duet] [--no-stitch]
                          [--no-comment] [--cover-ms 1200] [--brand-organic] [--brand-content] [--aigc] --confirm
    python3 publish.py status <publish_id>

Facts the user must know (from TikTok's developer docs):
  - Until the developer app passes TikTok's Content Posting API audit, Direct Post content is forced to
    private (SELF_ONLY) and only a handful of users can post through the app per day.
  - Direct Post must use a privacy level returned by `creator` for that account.
  - Commercial content must be disclosed (--brand-organic = promoting own business, --brand-content = paid partnership).
  - Realistic AI-generated content must be labeled (--aigc).
  - There is a per-creator daily cap on API posts.
Endpoints: open.tiktokapis.com/v2/post/publish/{creator_info/query, video/init, inbox/video/init, status/fetch}
"""
import json, math, os, sys, urllib.request, urllib.error

API = "https://open.tiktokapis.com/v2/post/publish"
MB = 1024 * 1024

def token():
    t = os.environ.get("TIKTOK_ACCESS_TOKEN")
    if not t: sys.exit("Set TIKTOK_ACCESS_TOKEN in your environment (your own OAuth token). Do not paste it into the chat.")
    return t

def call(path, body):
    req = urllib.request.Request(f"{API}/{path}", data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json; charset=UTF-8"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: d = json.load(r)
    except urllib.error.HTTPError as e:
        d = json.loads(e.read() or b"{}")
    err = (d.get("error") or {})
    if err.get("code") not in (None, "ok"):
        sys.exit(f"TikTok API error: {err.get('code')} - {err.get('message')} (log_id {err.get('log_id')})")
    return d.get("data") or {}

def chunks(size):
    # TikTok rules: chunks 5-64 MB, last chunk may absorb the remainder (up to 128 MB); files <= 64 MB go in one chunk.
    if size <= 64 * MB: return size, 1
    cs = 10 * MB
    return cs, size // cs

def upload(url, path, size, cs, n):
    with open(path, "rb") as f:
        for i in range(n):
            start = i * cs
            end = size - 1 if i == n - 1 else start + cs - 1
            f.seek(start); data = f.read(end - start + 1)
            req = urllib.request.Request(url, data=data, method="PUT", headers={
                "Content-Type": "video/mp4", "Content-Length": str(len(data)), "Content-Range": f"bytes {start}-{end}/{size}"})
            with urllib.request.urlopen(req, timeout=600) as r:
                print(f"  chunk {i + 1}/{n} -> HTTP {r.status}", file=sys.stderr)

def main():
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    def opt(n, d=None):
        if n in a:
            i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
        return d
    flags = {f: (f in a) for f in ("--confirm", "--no-duet", "--no-stitch", "--no-comment", "--brand-organic", "--brand-content", "--aigc")}
    a = [x for x in a if x not in flags]
    title, privacy, cover = opt("--title", ""), opt("--privacy"), opt("--cover-ms")
    mode = a[0]

    if mode == "creator":
        print(json.dumps(call("creator_info/query/", {}), indent=1, ensure_ascii=False)); return
    if mode == "status":
        print(json.dumps(call("status/fetch/", {"publish_id": a[1]}), indent=1)); return
    if mode not in ("draft", "direct") or len(a) < 2:
        print(__doc__); sys.exit(1)

    path = a[1]
    if not os.path.exists(path): sys.exit(f"no such file: {path}")
    size = os.path.getsize(path); cs, n = chunks(size)
    source = {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": cs, "total_chunk_count": n}
    if mode == "draft":
        endpoint, body = "inbox/video/init/", {"source_info": source}
    else:
        if not privacy: sys.exit("--privacy is required for direct posts. Run `creator` to see the allowed values for this account.")
        if len(title) > 2200: sys.exit("caption over 2200 characters")
        post = {"title": title, "privacy_level": privacy, "disable_duet": flags["--no-duet"], "disable_stitch": flags["--no-stitch"],
                "disable_comment": flags["--no-comment"], "brand_organic_toggle": flags["--brand-organic"],
                "brand_content_toggle": flags["--brand-content"], "is_aigc": flags["--aigc"]}
        if cover: post["video_cover_timestamp_ms"] = int(cover)
        if flags["--brand-content"] and privacy == "SELF_ONLY":
            sys.exit("TikTok does not allow branded-content (paid partnership) posts to be private. Choose another privacy level.")
        endpoint, body = "video/init/", {"post_info": post, "source_info": source}

    print(f"\n  MODE      {'DRAFT to TikTok inbox (human finishes the post in the app)' if mode == 'draft' else 'DIRECT POST'}")
    print(f"  FILE      {path}  ({size / MB:.1f} MB, {n} chunk{'s' if n > 1 else ''})")
    if mode == "direct":
        for k, v in body["post_info"].items(): print(f"  {k:<26}{v}")
    if not flags["--confirm"]:
        print("\n  DRY RUN - nothing sent. Re-run with --confirm after the user has explicitly approved these exact settings.\n")
        return
    d = call(endpoint, body)
    pid, url = d.get("publish_id"), d.get("upload_url")
    if not url: sys.exit(f"no upload_url returned: {d}")
    upload(url, path, size, cs, n)
    print(f"\n  uploaded. publish_id = {pid}")
    print(f"  check: python3 publish.py status {pid}")
    if mode == "draft": print("  The creator now gets an inbox notification in TikTok to finish and post it.")

if __name__ == "__main__":
    main()
