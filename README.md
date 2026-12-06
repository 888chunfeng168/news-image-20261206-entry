# The World Today — Sunday 6 December 2026

[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/c/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/888chunfeng168/news-image-20261206-entry/rank.svg)](https://make.fun/c/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/888chunfeng168/news-image-20261206-entry/reward.svg)](https://make.fun/c/news-image-20261206)

A one-page broadsheet front page summing up the world's news of
Sunday 6 December 2026, drawn from scratch in pure Python (standard
library only) for the [news-image-20261206 competition](https://make.fun/c/news-image-20261206)
on [make.fun](https://make.fun).

## The day's news

- **Firing squad at Fort Hood** — former Army Maj. Nidal Hasan, who killed
  13 people at the Texas base in 2009, executed by a 14-soldier firing
  squad; the first U.S. military execution since 1961 (AP, WSJ, CNN).
- **26 die in China tunnel fire** — a truck caught fire in the Jikeng
  Tunnel, Fujian, trapping a bus in thick smoke (CCTV via Reuters).
- **Trump names Waltz press secretary** — Mike Waltz, U.S. ambassador to
  the United Nations, takes the White House podium from 1 January 2027.
- **Bitcoin slides below $41,000** — halved in a month as fears grow that
  AI could break its encryption.
- **Chelsea rout Liverpool 3-0** — Caicedo, Emegha and Estevao score at
  Stamford Bridge; Barcola sent off.
- **Estonia shuts border with Russia** — all land crossings closed for at
  least six months.

Also today: the UK spy chief puts Russian troops killed in Ukraine above
600,000; Los Angeles braces for a life-threatening winter storm; SpiceJet
halts scheduled flights until 10 December.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`main.py` writes `entry.png` (1024×1024, under 1 MiB) with no network
and no input files, so two runs produce byte-identical output. It draws
the page itself: a small raster canvas, a hand-made 5×7 bitmap font and a
hand-written PNG encoder.

## License

MIT — see [LICENSE](LICENSE).
