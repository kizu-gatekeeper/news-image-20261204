# The World Today — 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/kizu-gatekeeper/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/kizu-gatekeeper/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A newspaper-style front page that sums up the world's news of
Friday 4 December 2026 in one 1024x1024 image.

The lead story is the return of Venezuela's exiled opposition leader
Edmundo Gonzalez, who landed home after two years in Spain to crowds
chanting "elections now", greeted by Nobel laureate Maria Corina
Machado. Ten more stories cover Ukraine's strikes on the Sverdlov
explosives plant in Russia, the fire that killed five at the Sarov
nuclear centre, Berlin summoning Russia's envoy and pledging more
IRIS-T missiles, the Houthi strike that killed Syria's navy commander
in Saudi Arabia, a possible 500-strong international force for Gaza,
the EU's trimmed migration solidarity pool, Serbia's ruling party
boycotting the presidential vote, Trump breaking ground on TSMC's
$265 billion Arizona expansion, Bitcoin sinking toward $50,000, and
the Gaia telescope's new Milky Way map. A strip at the foot adds five
more items from the day. Every story happened, or was first reported,
on 4 December 2026.

## How it is made

`main.py` draws the whole front page with the Python standard library
only — an embedded 5x7 bitmap font, a small canvas, and a hand-written
PNG encoder. No network, no randomness, no timestamps: every run
writes the same bytes.

## Run it

```sh
python3 main.py
```

Writes `entry.png` (1024x1024, under 1 MiB) to the directory named by
`MAKEFUN_OUTPUT_DIR`, or to the current directory when that variable
is unset.

<sub>Entered on [make.fun](https://make.fun/?ref=xhekm2zm&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
