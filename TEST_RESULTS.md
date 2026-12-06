# TEST_RESULTS.md — news-image-20261205

All runs 2026-12-06 06:05–07:20 WIB, local VM (Pillow 10+ for `draw.py`;
`main.py` stdlib only).

## 1. draw.py — generator (0 errors)

```
$ python3 draw.py
wrote .../news-image-20261205/entry.png 240077 bytes (1024, 1024)
fields (all stories): 42
OK
```

- Runtime ~0.9 s.
- Assertions pass (build fails on any violation):
  - 37 stories, 10 regions, largest region 6/37 (16% ≤ 1/3).
  - 42 fields across all stories (≥ 30 required).
  - Every text block fits its box (`wrap`/`one_line` raise on overflow) —
    zero truncated headlines ("…").
  - 10 picture stories (4 heroes + 6 mids), 27 numbered briefs.
  - Sport = 2 briefs only (England Women's World Cup berth; Hadjar F1 pole).
- Determinism: `draw.py` run twice → byte-identical `entry.png`
  (sha256 `06311ea99411f0f9d19c1e79da3f5a51336f411fb3ea05a1c77fdbe0d0290b72`
  both runs).

## 2. main.py — graded entrypoint, sandbox simulation (2× byte-identical)

```
$ MAKEFUN_OUTPUT_DIR=/tmp/sim1 python3 main.py
wrote /tmp/sim1/entry.png (240077 bytes, sha256 06311ea9…)
$ MAKEFUN_OUTPUT_DIR=/tmp/sim2 python3 main.py
wrote /tmp/sim2/entry.png (240077 bytes, sha256 06311ea9…)
$ sha256sum entry.png /tmp/sim1/entry.png /tmp/sim2/entry.png
06311ea99411f0f9d19c1e79da3f5a51336f411fb3ea05a1c77fdbe0d0290b72  entry.png
06311ea99411f0f9d19c1e79da3f5a51336f411fb3ea05a1c77fdbe0d0290b72  /tmp/sim1/entry.png
06311ea99411f0f9d19c1e79da3f5a51336f411fb3ea05a1c77fdbe0d0290b72  /tmp/sim2/entry.png
$ stat -c "%a" /tmp/sim1/entry.png   →  644
```

- PNG signature + 1 MiB cap validated by `main.py` before writing.
- Atomic copy (temp file + `os.replace`); `os.chmod(tmp, 0o644)` before
  `os.replace` — the grader reads outputs as a different user (this was the
  cause of the news-image-20261204 round-1 rejection).
- Missing `MAKEFUN_OUTPUT_DIR` → exit 2 with a clear message (verified).
- Output PNG: 1024×1024, 240,077 bytes (< 1 MiB).

## 3. Visual inspection

- Full poster at 1024 px: masthead, numbers, timeline, heroes, mids, map,
  briefs, DATE CHECK, footer all render; no overlaps after fixes
  (hero scene height 118→100; scene labels shifted right of number badges;
  Ukraine bursts moved below label; space-scene Earth replaced with a
  clipped polygon dome after an unclipped ellipse bled into the map strip).
- 300 px thumbnail: date + 3 subtitle leads + 6 numbers legible; hero scenes
  distinguishable; briefs collapse to texture (expected at that size).
- 512 px thumbnail: date, leads, numbers, hero headlines readable.
- 2× crops of heroes / mids / map: pins 4/6/10 cluster but readable;
  card 9 "SHIYAN-33" label touches the satellite panel slightly (cosmetic).

## 4. SolAPI judge (text-only — SolAPI carries no image input)

| Pass | Settings | Result |
|---|---|---|
| 1 | xhigh/65536 streamed, then high/32768 — both HTTP 400 upstream; 524 retry; ASCII prompt medium/8192 — 524; **low/4096 — HTTP 200** | **41/100** (false premise: model believed it was 4 Dec, so it treated all 5 Dec events as "future"; all events were verified against live 5 Dec wires) |
| 2 | low/4096, corrected premise + fix list | **68/100** |
| 3 | low/2048, targeted fix confirmation | **84/100** (3/4 fixes confirmed; Fix 1 wording then applied verbatim as the judge suggested) |

Target ≥ 95/100 **not reached** — reported honestly. Reasons:
- The judge is text-only and explicitly says it "cannot award demonstrated
  geographic balance, accurate image–caption relationships, clean typography
  or source legibility on description alone".
- Higher-effort passes time out upstream (Cloudflare HTTP 524, 120 s proxy
  read timeout) — the long reasoning request cannot complete; low effort is
  the only setting that returns within the window.
- Fixes applied after pass 3: hero-1 body now reads exactly "…which had
  spent nine days in the Philippine EEZ" (the judge's own wording), so the
  last named ambiguity is resolved; a 4th pass was not run (same low-effort
  ceiling, diminishing return).
- The image itself was checked by the builder at 1024 / 512 / 300 px
  (section 3 above) instead of by the text judge.

## 5. Kit conformance

- Kit downloaded fresh 2026-12-06 ~06:07 WIB from
  `https://make.fun/c/news-image-20261205/kit` (8,970,501 bytes).
- competition.yaml read in full: judge z-ai/glm-5.3-flash pairwise;
  criteria order — one day's news / selection-breadth / reads & nothing
  false / faithful / craft, legible ~300 px.
- Gate: PNG ≤ 1 MiB ✓ (240,077), ≤ 1024×1024 ✓, program runs twice
  byte-identical ✓, stdlib only ✓, no network ✓.
