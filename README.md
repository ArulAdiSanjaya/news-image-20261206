# news-image-20261206

[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/ArulAdiSanjaya/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/ArulAdiSanjaya/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

A one-page newspaper front page summing up the world's news of
**Sunday 6 December 2026** — the Fort Hood firing-squad execution, the
Reko Diq mine attack, the Jikeng Tunnel fire, and the F-16 down near the
Strait of Hormuz, plus an also-today ticker and a sources footer.

`render.py` draws the page with Pillow (1024×1024 PNG, deterministic).
`main.ts` validates the PNG byte by byte — magic, every chunk's CRC-32,
header fields, dimensions — and copies it to the output directory.

Entry for the [make.fun bounty](https://make.fun/bounty/news-image-20261206).
