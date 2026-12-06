# news-image-20261205 — THE SATURDAY ATLAS

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/tukiyatlampu/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/tukiyatlampu/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

One-day world news poster for **Saturday 5 December 2026** (1024×1024 PNG).
Built for the make.fun bounty `news-image-20261205` ($100, free entry).

## Files

| File | What it is |
|---|---|
| `entry.png` | The poster (1024×1024, 240,077 bytes, sha256 `06311ea9…`) |
| `draw.py` | Build-time generator (Pillow, runs locally). Draws the whole poster from the story data in the file. Deterministic: re-running produces byte-identical output. |
| `main.py` | Graded entrypoint, **stdlib only**. Copies `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`, validates PNG signature + 1 MiB cap, atomic copy, mode `0644` (the grader reads outputs as a different user). |
| `fonts/` | Liberation Sans + DejaVu (bundled; the grader never runs `draw.py`). |
| `README.md` | This file. |
| `TEST_RESULTS.md` | QA + sandbox-sim evidence. |
| `GATE-EVIDENCE.md` | Hard-gate checklist, consensus top-5 audit, source ledger, judge scores. |
| `LICENSE` | MIT (from the kit starter). |
| `.makefun/owner.json` | Wallet claim file (58 bytes). |
| `prompt.txt` | The build task text for this package. |

## The poster

- **Masthead:** date "Saturday 5 December 2026" as the largest element;
  subtitle names the 3 consensus leads (South China Sea water cannon,
  Reko Diq hostages, Nigeria raids).
- **DAY IN NUMBERS** strip directly under the masthead (6 figures, each with
  a superscript story number): 30+ killed Nigeria, 8 hostages Reko Diq,
  25 missiles downed Ukraine, 12,500 Ebola cases, 600,000+ Russian troops
  killed, Bitcoin below $50,000 (Fri 4 Dec close).
- **UTC timeline** ("AS REPORTED IN UTC", 7 beats) + **STORIES BY REGION**
  bar (10 regions, counts sum to 37).
- **Hero tier (4 picture stories, full scenes/maps):** South China Sea water
  cannon ×2, Reko Diq mine attack, Nigeria Plateau raids, Ukraine overnight
  strikes — the day's consensus top-5 wire leads (see GATE-EVIDENCE.md).
- **Mid picture stories (6):** F-16 friendly-fire claim, Gaza floods, Bitcoin
  crash (dated Fri 4 Dec chart + Sat 11:17 UTC quote), Fort Hood execution,
  China orbital weapon test, MI6 600,000+ toll.
- **Briefs 11–37**, numbered in reading order, each with region + 2 sources +
  confidence tag (CONFIRMED / REPORTED / CLAIM / OFFICIAL). Sport = 2 briefs
  only, never a picture story.
- **Dotted world map** with red numbered pins 1–10 (picture stories) and navy
  dots 11–37 (briefs), caption states pin-vs-dot.
- **DATE CHECK** band split per day (FRI 4 DEC / THU 3 DEC / WED 2 DEC /
  NOT YET) + footer with sources and HOW TO READ.

## Build

```sh
python3 draw.py            # writes entry.png (needs Pillow, local only)
MAKEFUN_OUTPUT_DIR=out python3 main.py   # graded entrypoint (stdlib only)
```

## Verification notes

- Every date printed was verified with `date -d`: Sat 5 / Fri 4 / Thu 3 /
  Wed 2 Dec 2026.
- Ukraine toll uses the later authorities count (10 killed), not Zelenskyy's
  early Telegram post (4). Gaza uses "thousands of tents" + the Sat child
  death + Guterres call — the 22,000-tents figure was a Wed 2 Dec report and
  is listed in DATE CHECK, not in a story. Bitcoin numbers use the Fri 4 Dec
  close on a dated chart, plus a Sat 11:17 UTC quote ($43,843) for the
  Saturday link.
- `draw.py` asserts every text block fits its box (no "…" truncation) and
  asserts story count (37), region count (10), largest region ≤ 1/3,
  field count (42).
- Judge (gpt-6.1-sol, text-only passes — SolAPI carries no image input):
  pass 1: 41/100 (false "future events" premise — the model believed it was
  4 Dec; all events were verified against live 5 Dec wires), pass 2: 68/100,
  pass 3: 84/100 after fixes. The 95 target was not reached: the text-only
  judge cannot see the PNG, and higher-effort passes time out upstream
  (Cloudflare 524 > 120 s). Visual inspection (full size + 300 px thumbnail)
  by the builder covers the image itself; see TEST_RESULTS.md.
