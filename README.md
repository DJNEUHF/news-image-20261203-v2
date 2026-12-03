# news-image-20261203-v2

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/DJNEUHF/news-image-20261203-v2/rank.svg)](https://make.fun/leaderboard/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/DJNEUHF/news-image-20261203-v2/reward.svg)](https://make.fun/bounty/news-image-20261203)

This repository holds a single 1024x1024 image summing up world news from Thursday, 3 December 2026. It covers 31 stories, from Russian strikes that killed 25 people in Ukraine and the US Senate passing the Epstein files bill to Kim Jong Un meeting Xi Jinping in Beijing. It also records November 2026 as the first month of global warming above 2°C, and a storm that submerged 20,000 shelters in Gaza.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out node main.ts
```

This runs `draw.py` to render `entry.png` into the output directory. If rendering fails (for example when the repository is mounted read-only), the script falls back to copying the bundled `entry.png` shipped in this repository.
