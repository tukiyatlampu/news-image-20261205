# GATE-EVIDENCE.md — news-image-20261205

News day: **Saturday 5 December 2026** (verified `date -d`: Sat 5 / Fri 4 /
Thu 3 / Wed 2 Dec 2026). Bounty: $100, free entry (entry_fee null verified),
deadline 2026-12-07T00:00:00Z (07 Dec 07:00 WIB).

## Hard gates (kit competition.yaml)

| Gate | Evidence |
|---|---|
| Square PNG 1024×1024, ≤ 1 MiB | 1024×1024, 240,077 bytes |
| Program runs twice byte-identical | `draw.py` 2× → sha `06311ea9…` both; `main.py` 2× sim → same sha |
| Stdlib only, no network | `main.py` imports only os/shutil/sys; `draw.py` is the local build-time generator (Pillow, never graded) |
| 37–49 stories | 37 (10 picture + 27 briefs) |
| 10–15 regions | 10 (E. Asia 2, S. Asia 6, Africa 3, Gulf 6, Levant 2, W. Europe 5, E. Europe 2, N. America 6, LatAm 2, Global 3) |
| 30+ fields | 42 (asserted in draw.py) |
| Date = largest masthead element | "Saturday 5 December 2026", 52 px — largest text on the poster |
| Subtitle names 3 consensus leads | SCS water cannon · Reko Diq hostages · Nigeria raids |
| DAY IN NUMBERS under masthead | 6 figures, superscript story numbers |
| UTC timeline 5–8 beats | 7 beats, label "AS REPORTED IN UTC" |
| STORIES BY REGION bar | 10 regions, counts sum to 37 |
| DATE CHECK per day + NOT YET | FRI 4 DEC / THU 3 DEC / WED 2 DEC / NOT YET columns |
| Confidence tag on EVERY story | CONFIRMED / REPORTED / CLAIM / OFFICIAL on all 37 |
| 2 sources per story | Every story lists 2 sources |
| Briefs numbered in reading order, zero "…" | 11–37, 3 cols × 9 rows; wrap asserts no overflow |
| Sport max 2–3 briefs, never picture story | 2 briefs only (#34 England Women, #35 Hadjar pole) |
| Map with pin-vs-dot caption | Red pins 1–10 (picture stories), navy dots 11–37 (briefs); caption states it |
| Weekday verified for every printed date | `date -d` for Sat 5 / Fri 4 / Thu 3 / Wed 2 Dec 2026 |
| owner.json | 58 bytes exactly, `{"wallet": "G9dDsodYieJBpsE5wBZS2drwBBRrRCF6ait6z7fhdod"}` + newline |

## Consensus top-5 audit (BEFORE locking heroes)

All five are picture stories 1–5, verified across wire front pages
(Reuters / AP / Al Jazeera / CNN):

1. **South China Sea water cannon** — Reuters lead 17:25 UTC; also GMA,
   Inquirer, Straits Times, Manila Times. CCG-4304 fired TWICE at BRP
   Teresa Magbanua off Luzon, blocking it from research ship Tan Suo Er
   Hao (nine days in the Philippine EEZ); crossed bow 11× in < 2 h, closed
   to 73 m; crew safe. → Hero #1.
2. **Reko Diq mine attack, Balochistan** — AP + Al Jazeera: 8 hostages
   killed (1 Australian, 2 South Africans, 5 Pakistanis), 7 attackers dead,
   1 soldier killed; attack night of 4/5 Dec.
3. **Nigeria Plateau raids** — Reuters + Al Jazeera: at least 30 killed,
   homes burned in Barkin Ladi and Bokkos; no group claimed it.
4. **Ukraine overnight strikes** — AP + Al Jazeera: 25 cruise missiles, all
   shot down (Kyiv claim), 120+ drones launched, **at least 10 killed**
   (later authorities count — NOT Zelenskyy's early Telegram post of 4).
5. **F-16 cause disputed** — Al Jazeera + CNN: jet down Fri 4 Dec, pilot
   rescued by drone boat; Sat: Iran claims friendly fire, Mehr withdrew its
   shoot-down claim, US investigating.

## Source ledger (claim-level)

| # | Story | Sources (wire, dated 5 Dec 2026 unless noted) |
|---|---|---|
| 1 | SCS water cannon | Reuters, "China says it used water cannon against Philippine vessel in South China Sea", 17:25 UTC; GMA, "China blasts water cannon at BRP Teresa Magbanua off Ilocos Norte" |
| 2 | Reko Diq | AP (attack tolls); Al Jazeera, "Reko Diq attack: can Pakistan protect its biggest mining bet" |
| 3 | Nigeria raids | Reuters, "At least 30 killed in attacks in Nigeria's Plateau state", 5 Dec; Al Jazeera |
| 4 | Ukraine strikes | AP news summary 17:02 EST; Al Jazeera |
| 5 | F-16 | CNN, "US fighter down in Strait of Hormuz, pilot rescued" (4 Dec); Al Jazeera, "US F-16 jet crashes near Strait of Hormuz", 02:14 UTC 5 Dec; Al Jazeera (Iran claim, US investigation, 5 Dec) |
| 6 | Gaza floods | Al Jazeera (boy of five among dead, 5 Dec); UN (Guterres presses Israel on aid, 21:16 UTC 5 Dec) |
| 7 | Bitcoin | Yahoo Finance + Bloomberg (Fri 4 Dec close, low $41,679); Crossvol (Sat 11:17 UTC $43,843) |
| 8 | Fort Hood execution | AP (1:17pm CT = 19:17 UTC); USA Today live updates 5 Dec; CNN |
| 9 | Orbital weapon test | Reuters, "China's 'brazen' weapon test lifts veil on space warfare, US admiral says", 5 Dec; The War Zone (Reagan Forum, Paparo; Shiyan-33, late Oct) |
| 10 | MI6 600,000+ | AP (via Times of Israel); CNN, "Russia–Ukraine MI6", 5 Dec (Doha Forum) |
| 11–37 | Briefs | Reuters / AP / Al Jazeera / CNN / BBC / others, as listed on each brief |

## Date-check reasoning

- **Fri 4 Dec (excluded as stories):** F-16 crash itself, Gaza force
  announced (500 troops), Waltz named press secretary, Fri market close,
  Sarov nuclear-centre blast. The F-16 and Bitcoin appear ONLY via their
  Saturday developments (Iran claim; Sat 11:17 UTC quote) or on a dated
  chart (Bitcoin, labelled "FRI 4 DEC").
- **Thu 3 Dec:** Germany IRIS-T order, Russia summons UK/France envoys,
  Huang Senate testimony, WMO El Niño update.
- **Wed 2 Dec:** UAE quits Sudan Quad, Buffett death, Kyiv mall strike,
  Gaza tents first flooded (the 22,000-tents figure was a Wed 2 Dec report —
  poster says "thousands of tents" + Sat child death + Guterres call).
- **NOT YET:** results/claims not yet known at press time (e.g. Barrow
  third-term bid is a "seeks" story; Gambia vote outcome pending).

## Deliberate non-fixes (judge vs winner evidence)

The text-only SolAPI judge (pass 2/3) argued for: cutting to ~6 stories,
dropping DATE CHECK, dropping the map markers, shrinking the date. All
contradict **8 postmortems of actual winning posters** (29–49 stories,
date-largest, DATE CHECK, pin map, 10 picture stories) and were NOT applied.
Applied instead: hero-1 wording ("which had spent nine days in the
Philippine EEZ"), F-16 headline leading with "IRAN CLAIMS", Ukraine
launched-vs-intercepted split, "Indian Oil" disambiguation, FY27 deficit
tag, "30+" strip figure, Sat 11:17 UTC Bitcoin quote, timeline relabel
"AS REPORTED IN UTC", Fort Hood beat as a report-time item.

## Judge scores (gpt-6.1-sol, text-only; SolAPI has no image input)

- Pass 1: **41/100** — false premise (model believed it was 4 Dec).
- Pass 2: **68/100** — corrected premise.
- Pass 3: **84/100** — 3/4 fixes confirmed; the 4th (hero-1 wording) then
  applied verbatim as the judge suggested.
- Target ≥ 95 **not reached** (honest report): text-only judge cannot assess
  the image; higher-effort passes time out upstream (HTTP 524 > 120 s).
  Image checked by the builder at 1024 / 512 / 300 px (see TEST_RESULTS.md).
