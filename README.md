[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/akbare12/news05-b444-repo/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard)
[![reward](https://make.fun/badge/news-image-20261205/akbare12/news05-b444-repo/reward.svg)](https://make.fun/bounty/news-image-20261205)

# World News — Saturday 5 December 2026

A single 1024px-wide news sheet for the make.fun bounty
[news-image-20261205](https://make.fun/bounty/news-image-20261205):
36 numbered stories, 13 pictured scenes, a KPI strip, a pinned world
map, an ALSO list and a DATE CHECK box. Every item carries a status
label — CONFIRMED, REPORTED, CLAIM or SCHEDULED — so disputed and
not-yet-done items are never presented as settled fact.

## How it runs

- `gen.py` renders `entry.png` at build time with Pillow.
- `main.py` is standard-library only; it copies the committed
  `entry.png` into `$MAKEFUN_OUTPUT_DIR` for the grader.

## Entry

Built for [make.fun](https://make.fun/bounty/news-image-20261205).
Ranges are kept as ranges; scheduled items are labelled as such.
