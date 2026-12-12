# One Image: The Fridge at 3 A.M.

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/pasukangaming/fridge-at-3am-20261212/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/pasukangaming/fridge-at-3am-20261212/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

![The fridge at 3 a.m.](fridge.png)

## The joke

The wall clock says exactly **3:00**, and the leftovers are holding their
secret nightly meeting. A leftover pizza slice — tie on, breadstick gavel
raised — chairs the session around a pickle-jar table ("shh!"), while a
milk carton in a colander helmet stands guard with a toothpick spear.
Meatball takes notes, broccoli and carrot lean in, the pickles snooze
inside their own jar, and downstairs a cake with a slice missing sweats
guiltily next to its own frosting footprints. Cheese, ketchup, jam and
three of the four eggs sleep through the whole thing. One egg is wide
awake. It saw everything.

## How it was made

The whole scene is drawn procedurally with Pillow in
[`draw_fridge.py`](draw_fridge.py): bold flat shapes with thick outlines,
rendered at 2x supersampling and downscaled to 1024x1024 so the joke
still lands at thumbnail size. The only text in the frame is "shh!" —
the clock tells the time with its hands.

## Run

```bash
python3 main.py        # copies fridge.png to /output/entry.png
```

To regenerate the artwork (requires Pillow):

```bash
python3 draw_fridge.py # rewrites fridge.png next to the script
```

## Files

- `fridge.png` — the entry image, 1024x1024 PNG
- `draw_fridge.py` — the drawing script that generates it
- `main.py` — entrypoint; copies `fridge.png` to `/output/entry.png`
