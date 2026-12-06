# THE SATURDAY WIRE — Saturday 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/irwan11795/makefun-news-image-20261205-meguri/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/irwan11795/makefun-news-image-20261205-meguri/reward.svg)](https://make.fun/bounty/news-image-20261205)

**Saturday 5 December 2026: 41 dated stories, 15 drawn scenes, map, date check**

One-page broadsheet of the world in one day — 41 stories that happened or
were first reported on Saturday 5 December 2026, all date-checked. Black-band
wire-bulletin design: black masthead, signal-red result tags, grotesque sans
headlines, flat bright scenes built to read at thumbnail size.

- **Strip:** 12 Ukraine killed · 8 Reko Diq hostages · 26 Fujian tunnel dead ·
  ≥50 Nigeria killed · 1,146,474 Gambia voters · 260 Huang "don't recall"
- **Heroes:** Ukraine 12 (Kyiv + Kaniv dam, 12 candles counted) · Reko Diq 8
  (8 helmets counted) · Hasan executed at Fort Hood, 13:17 CST, first US
  military execution since 1961
- **Map:** 13 pins at true coordinates on Natural Earth 50m coastlines
- **Date check:** excluded — Spain vote (29 Nov), KOSPI / payrolls / RBI
  (4 Dec), Sarov (3–4 Dec). Claims drawn as claims, never as fact
  (F-16 cause unconfirmed; IRGC "5 tankers" unverified).

## Files

- `main.py` — stdlib-only entrypoint; copies the committed `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png`. The grader image has no Pillow, so the
  entrypoint must stay stdlib-only.
- `render.py` — the full renderer (Pillow, build time only). Re-run it to
  reproduce `entry.png` byte-identically: `python3 render.py`.
- `entry.png` — the submitted 1024×1024 page.
- `data/coast.json` — simplified Natural Earth 50m coastlines.
- `fonts/` — subset Liberation Sans/Serif (OFL), rebuilt from the system
  fonts with the project's own subsetter.

## Reproduce

```sh
python3 render.py   # writes entry.png (needs Pillow)
```

Deterministic: no clock, no randomness, no network.
