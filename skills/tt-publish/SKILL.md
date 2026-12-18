---
name: tt-publish
description: >-
  Upload a finished video to the user's OWN TikTok account through TikTok's official Content Posting API
  - as an inbox draft by default, or Direct Post with privacy, comment/duet/stitch, commercial-content and
  AI-label settings - only after the user approves the exact settings. Use for "upload ke TikTok lewat
  API", "auto posting TikTok", scheduling via API, Content Posting API setup, TikTok developer app,
  or checking a publish status. Not for posting to anyone else's account and not for browser bots.
---

# tt-publish

The only skill in the pack that touches the account - so it has the strictest gate.

```bash
python3 publish.py creator                      # connected account + allowed privacy levels
python3 publish.py draft video.mp4              # dry run
python3 publish.py draft video.mp4 --confirm    # upload to the TikTok inbox as a draft
python3 publish.py direct video.mp4 --title "caption" --privacy PUBLIC_TO_EVERYONE [--brand-organic|--brand-content] [--aigc] --confirm
python3 publish.py status <publish_id>
```

## Setup (the user does this once, themselves)

1. developers.tiktok.com → create an app → add **Login Kit** + **Content Posting API** (enable Direct Post
   only if needed).
2. Authorize their own account via OAuth with scope `video.upload` (drafts) and/or `video.publish` (direct).
3. Put the access token in their environment as `TIKTOK_ACCESS_TOKEN`. **Never ask for the token in chat,
   never write it to a file in the project, never echo it.** If they paste one, tell them to revoke it.
4. Facts to tell them up front: until the app passes TikTok's audit, Direct Post is forced private
   (SELF_ONLY) and only a few users/day can post through it; there's a daily per-creator cap; the audit
   takes weeks. For most creators, **draft mode** (then tap Post in the app) is the right choice. Scheduling
   tools (TikTok's own scheduler in TikTok Studio, or audited partners) are an alternative.

## Every post

1. Run `tt-preflight` first.
2. Run the dry run and show the user the exact caption, privacy, toggles, AI label, commercial disclosure.
3. Ask a yes/no question naming the action ("Upload video.mp4 ke inbox TikTok kamu sebagai draft?").
   Only on an explicit yes in this conversation, re-run with `--confirm`. One approval = one post.
4. Check `status` and report the publish_id and result.

Never: post to an account that isn't the user's, bulk-post near-duplicates, add watermarks/promo overlays to
the video (against TikTok's sharing guidelines), mark paid content as non-commercial, or set branded content to private.
