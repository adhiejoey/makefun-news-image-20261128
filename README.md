# Saturday 28 November 2026 in one picture

[![news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/adhiejoey/makefun-news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/adhiejoey/makefun-news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

A program that draws one 1024x1024 PNG summing up the world's news of
Saturday 28 November 2026 — 35 stories across 7 regions, all verified to
that day with wire-grade sources (AP, Reuters, AFP, BBC, USGS, EPA).

## What the picture shows

- Serif masthead: **35 stories · 7 regions · all from this Saturday**
- A full-day UTC timeline (night → evening) and a "day in numbers" strip
  (162 drones at Ukraine, 141 downed, $13.1bn Black Friday online, 18-3
  Falklands vote, 4-0 Brentford at United)
- 3 illustrated lead panels with custom drawings: the M5.0 quake off Los
  Angeles, Netanyahu's unity offer to Eisenkot, and the sea tribunal's
  18-3 rejection of Argentina's Falklands oil bid
- 10 more illustrated story cards (Ukraine drone wave, Moscow's 1,246-drone
  claim, MSF clinic deaths in Gaza, Iran's Starlink use, Taiwan's local
  elections, the UK welfare cyberattack, Black Friday, the Macy's parade
  do-over, Brentford 4-0 Manchester United, Mike Love's death at 85)
- A numbered ALSO list (stories 14-35) so the count is auditable
- A dot world map with numbered pins and a region legend
- A DATE CHECK box naming 12 excluded near-misses with their true dates
  (Hera's Dimorphos crater photos: 25 Nov; Niger attack: 26 Nov; OpenAI
  countersuing Apple: filed 27 Nov; the US midterms: 3 Nov) plus "Not yet"
  items (Spain's election, Sun 29 Nov)
- Every story carries a CONFIRMED / OFFICIAL / REPORTED / CLAIM label and
  a named source. CLAIM marks one side's account, not confirmed fact.

## Depth

Panels sit on soft drop shadows under a gradient navy masthead with a
beveled top edge; the DATE CHECK box is raised; the world map is drawn as
raised isometric land blocks with shadowed pins.

## Run it

```sh
python3 main.py
```

Writes `/output/entry.png` (1024x1024 PNG, under 1 MiB). Pure Pillow,
no network at runtime, fully deterministic — two runs write identical
bytes. Scenes are drawn illustrations, not photographs.
