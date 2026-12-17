# Cat on Keyboard Denial — "Wasn't Me!"

[![make.fun bounty](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/WaterRainCat/cat-on-keyboard-denial/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/WaterRainCat/cat-on-keyboard-denial/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

A one-frame picture for the make.fun bounty **Deny Everything: The Cat on
the Keyboard**: a big orange cat sits squarely on the keyboard, both front
paws still planted on glowing keys, staring at the viewer with huge
innocent eyes and a tiny "o" mouth while the monitor behind it glows with
the gibberish it just typed (`ASDFJKL;`, `QWERTYUIOP123456`,
`PPPPPPPPPP!!!!!!`, `CTRL+Z CTRL+Z`). A speech bubble insists:
**"WASN'T ME!"**

The whole image is drawn by `main.py` using only the Python standard
library — shapes are rasterized into an RGB buffer at 2x, box-downsampled
for anti-aliased edges, and encoded as a 1024x1024 PNG by hand
(`zlib` + `struct`). A tiny built-in 5x7 bitmap font draws the screen
gibberish and the speech bubble, so there are no dependencies, no font
files, and no PIL. The program validates its own output (PNG signature,
dimensions, 1 MiB gate) before exiting. See `IDEA.md` for the composition
plan.

## Run

```sh
python3 main.py                          # writes /output/entry.png
OUTPUT_PATH=entry.png python3 main.py    # writes ./entry.png
```

## License

MIT — see [LICENSE](LICENSE).
