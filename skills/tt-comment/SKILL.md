---
name: tt-comment
description: >-
  Triage a TikTok comment section into piles (questions, objections/hate, praise, buying intent,
  content ideas), draft replies in the user's voice, pick what to pin, and turn the best questions into
  reply-with-video ideas. Use for "balas komen TikTok", "komen negatif", "komentar haters", "ide konten
  dari komen", community management, pinned comment, or when a video blows up and comments pile up.
---

# tt-comment

Comments are free research and the cheapest content engine on TikTok (reply-with-video).

```bash
python3 ../tt-teardown/fetch.py comments <video-url> --limit 300 --out comments.json
```

(If fetching fails, the user can paste comments or screenshots.)

## Piles

1. **Questions** → reply short + mark the best 3 as **reply-with-video** ideas (the comment sticker is the
   hook; the answer is the video).
2. **Buying intent** ("link?", "beli di mana", "ready?", sizes) → answer precisely, point to the Shop link /
   keranjang kuning; these get replied first.
3. **Objections / criticism** → the honest ones get a calm, specific reply (they're what silent viewers think);
   factual errors in the video get acknowledged and corrected.
4. **Hate / spam / harassment** → don't feed it. Hide, filter keywords, restrict or report - suggest TikTok's
   comment filters. Never draft insults, never dox.
5. **Praise** → like + a short human reply to a handful; no copy-paste replies.
6. **Content ideas** → misunderstandings, "part 2?", debates → the next video list.

## Rules

Reply in the voice file's voice. Reply fast in the first hours after posting while the video is being tested.
Pin a comment that adds value (answer to the most-asked question, a correction, or the product detail).
Never write fake comments, sockpuppet replies, or "comment bait" pins.

## Hand back

Counts per pile, the 10-20 replies to send (copyable, each tagged with which comment), the comment to pin,
3 reply-with-video ideas with hooks (score them with `../tt-script/hookscore.py`), and filter keywords.
End with: **gas balas, atau ada yang mau diubah?**
