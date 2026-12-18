---
name: tt-audit
description: >-
  Audit a whole TikTok account - profile, positioning, content mix, hooks, packaging, retention,
  originality and guideline risks, Shop setup - and end with ONE fix, not twenty. Use for "audit akun
  TikTok aku", "kenapa akun aku gak naik", "akun sepi", "kena shadowban?", "views mentok", account
  review before a brand deal, or a competitor account review.
---

# tt-audit

Twenty fixes means zero fixes. The audit ends in ONE.

## Gather (run what you can, ask for the rest)

```bash
python3 ../tt-teardown/fetch.py profile @handle --limit 40 --out acct.json
python3 ../tt-trend/swipe.py acct.json --min 1.8          # the account's own outliers
python3 ../tt-analytics/analytics.py export.csv            # if they share a Studio export
```

Plus: profile screenshot, 3 best and 3 worst videos (links), goal, posting history, any guideline
warnings / "ineligible for FYP" notices in TikTok Studio.

## Checklist (score each Red / Amber / Green with evidence)

| area | checks |
|---|---|
| Positioning | Is it obvious in 3 seconds on the profile who it's for and why follow? Name/bio searchable? |
| Consistency | Same viewer and recognisable series, or a random mix? |
| Hooks | First 3s of the last 10 videos: greeting/slow starts? SAID/SHOWN/SEEN aligned? (`tt-script` hookscore) |
| Retention | Hold and 1s/3s retention vs own median (`tt-analytics`) |
| Packaging | Captions/keywords/hashtags (`tt-seo` caption.py on 3 posts), covers readable in the grid |
| Quality signals | Share and save rates, follows per 1k views |
| Distribution | For You share; any "not eligible for FYP" flags; originality (reposts, watermarks, unedited clips, AI spam); engagement bait |
| Compliance | AI labels on realistic AI, commercial disclosure, claims, music rights for business accounts |
| Cadence | Gaps, bursts, deleted-and-reposted videos |
| Shop (if any) | Product in first 3s, GPM by video, showcase tidy |

## The ONE fix

Pick the Red item upstream of the others (usually: positioning → hooks → packaging, in that order; a
distribution/eligibility problem trumps everything). State it, why it's first, exactly what to do in the next
5 videos, and which skill does it. List the rest as "after that".

"Shadowban" claims: look for a specific cause (guideline strike, ineligible content, originality, bait) and
check Studio's account status; don't diagnose a mystery penalty.

## Hand back

The R/A/G table, the ONE fix, the 5-video experiment, the "after that" list. End with: **gas perbaiki, atau mau dibedah lebih dalam?**
