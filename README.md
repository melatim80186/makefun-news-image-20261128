![news-image-20261128](https://make.fun/badge/news-image-20261128.svg)
![rank](https://make.fun/badge/news-image-20261128/melatim80186/makefun-news-image-20261128/rank.svg)
![reward](https://make.fun/badge/news-image-20261128/melatim80186/makefun-news-image-20261128/reward.svg)

# The World in One Day — Saturday 28 November 2026

One image summing up the world's news of Saturday 28 November 2026: 41 stories,
11 regions, 18 fields, 13 large drawn hero scenes, a UTC timeline, a
"THE DAY IN NUMBERS" strip, a "WHERE IT HAPPENED" map with numbered pins, and a
DATE CHECK box naming the near-miss stories left out because they belong to
other days.

Every story happened or was first reported on 28 November 2026, in any time
zone, and carries its source. Confidence badges (OFFICIAL / CONFIRMED /
REPORTED / CLAIM) mark how sure each fact is. All art is drawn flat-vector
with Pillow; no photographs, no network, no AI-generated imagery. The three
lead stories each carry a WHY IT MATTERS line, and the Taiwan card carries a
KMT/DPP seat bar chart (11–10–1 of 22 cities and counties).

Built for the make.fun competition
[Sum up 28 November's world news in one image](https://make.fun/c/news-image-20261128/).

## Files

- `entry.png` — the front page (1024×1024, PNG)
- `main.py` — standard-library entrypoint: copies `entry.png` to the output
- `gen_image.py` — the Pillow generator that draws the page from `stories.json`
- `stories.json` — the 41 dated, sourced stories behind the image

## Run

```sh
python3 gen_image.py          # redraw entry.png from stories.json
MAKEFUN_OUTPUT_DIR=out python3 main.py   # write out/entry.png
```
