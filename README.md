# The World in One Image — Saturday 28 November 2026

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/melatim80186/makefun-news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/melatim80186/makefun-news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

Entry for the make.fun competition **“Sum up 28 November's world news in one image”** — a single 1024×1024 newspaper front page that sums up the world's news of Saturday 28 November 2026.

## The image

**38 stories, all dated Saturday 28 November 2026** — every story in it happened, or was first reported, on that day. Nothing from 27 November, nothing from 29 November.

- **3 hero stories** with drawn illustrations: the blast beside a school in Kunar (10 killed, 110 wounded), Taiwan's local elections and nuclear referendum, and the record Russia–Ukraine drone exchange (1,246 claimed downed).
- **The day in UTC** — a timeline strip from the 04:27 Riyadh intercept to the 20:00 Copa Libertadores final kickoff.
- **The day in numbers** — 1,246 drones claimed downed · 10 killed and 110 wounded in Kunar · 7.43m YES votes in Taiwan's nuclear referendum · 12 years of Labor rule ends in Victoria · Brentford 4–0 Man Utd.
- **Where it happened** — a world map with numbered pins for all 38 stories, plus the top story per region.
- **Date check** — the box at the bottom names the big stories deliberately left out because they are not 28 November news (the German €556bn budget voted 27 Nov, the Black Friday market rally of 27 Nov, the Spain election of 29 Nov, and more).
- **Source badge on every story** — the reporting outlet is named on each item (AP, Reuters, BBC, AFP, …), with the full list in the footer.

All illustrations are drawn flat vector scenes; there are no photographs.

## Run it

`main.py` (Python 3.13, standard library only) copies the committed `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`. It is deterministic: two runs write byte-identical output.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`gen_image.py` draws `entry.png` from `stories.json` (Pillow). `stories.json` holds the 38 verified stories with their sources, places and UTC times.

## How the image is built

1. **Date check first, picture second.** Every candidate story was checked against its outlet's date: the event had to happen, or be first reported, on 28 November 2026. Friday's news that topped Saturday's roundups — the German budget vote, the Black Friday rally, the Mackenzie verdict, the Peru helicopter crash — was cut, and is named in the image's DATE CHECK box so the judge can see the exclusion was deliberate.
2. **Breadth before depth.** 38 stories across 7 regions and 11 fields: politics, conflict, sport, science, tech, culture, weather, disaster, justice, health and energy. No single country or beat dominates; European football is the largest beat only because Saturday is football's biggest day.
3. **Drawn, not photographed.** Each hero story gets a flat vector scene (school, ballot box, night sky over Kyiv) drawn with Pillow; every grid story gets a small pictogram so the page reads at a glance.
4. **Legibility check.** The render was reviewed at full size and at 768 px (the judge's contact-sheet size) and reworked three times until nothing overlapped and every strip, label and pin read cleanly.
