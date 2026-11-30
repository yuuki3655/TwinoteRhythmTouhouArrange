# TwinoteRhythm: Touhou expansion

**東方Projectの二次創作です。**
This is a Touhou Project fan work (二次創作). It is unofficial and has no
connection to 上海アリス幻樂団 (Team Shanghai Alice).

- 原作: 東方Project © 上海アリス幻樂団
- この拡張は[東方Projectの二次創作ガイドライン](https://touhou-project.news/guideline/)に従って制作・公開しています。
- This expansion follows the
  [Touhou Project fan work guideline](https://touhou-project.news/guideline/).

This folder is an **expansion** for
[TwinoteRhythm](https://github.com/yuuki3655/TwinoteRhythm), a rhythm game
for the Game Boy Color: songs that live outside the engine's repository and
are built into their own ROM. It is also an example of how to add your own
songs to the game (see "Making your own expansion" below).

**[Play it in your browser](https://yuuki3655.github.io/TwinoteRhythmTouhouArrange/)**

## Songs

| Song | Original | Notes |
|---|---|---|
| `unowen.py`: U.N.オーエンは彼女なのか？ (U.N.OWEN WAS HER) | 東方紅魔郷 Extra stage boss theme | 155 BPM, about 87 s, in the original's meters (5/4 riff, 4/4, a silent 2/4 bar); EASY 3, NORMAL 6, HARD 9; scene: fireworks over a mountain shrine at night (our own art, `scenes/unowen`) |

## What is in here, and what is not

The music is ZUN's; its Game Boy arrangement is made by us:

- **Scores** (`*.py`): ZUN's music in our own Game Boy arrangement, with our
  charts. What they take from the original stays ZUN's (see
  [License](#license)).
- **Scenes** (`scenes/`) are drawn by us.

Not in here, and never added:

- No music, sound or image files from the original games or albums, and no
  data taken out of them (no MIDI, ripped music data, sprites or
  screenshots).
- Nothing from other people's arrangements or covers: no accompaniment,
  harmony, bass, form or tempo of theirs. An arrangement belongs to its
  arranger (the guideline: 「二次創作物を、その二次創作者に無断で再利用する行為」
  is not allowed).

The expansion and its ROM are free. They are not sold, and they are not
funded by crowdfunding or sponsorships.

Each song puts itself in the album `TOUHOU ARRANGE` (東方アレンジ, the usual
name for Touhou fan arrangements; `Song(album=...)`, which takes ASCII only),
so the ROM's song select also says that these songs are fan arrangements,
even when the ROM is shared without this README.

## Building

Clone this repository next to TwinoteRhythm, into a folder named
`twinoterhythm_touhou_songs` (the name gives the ROM and the make targets
theirs).

```sh
git clone https://github.com/yuuki3655/TwinoteRhythm.git twinoterhythm
git clone https://github.com/yuuki3655/TwinoteRhythmTouhouArrange.git twinoterhythm_touhou_songs
```

```
twinoterhythm/                 the engine
twinoterhythm_touhou_songs/    this repository
```

The engine builds the expansions you list in `EXPANSIONS`. (Cloned under
another name, the ROM and the targets are named after that folder.)

Then, in `twinoterhythm/` (see its README for the tools it needs):

```sh
X=../twinoterhythm_touhou_songs
make touhou EXPANSIONS=$X       # build/twinote_rhythm_touhou.gbc: the engine's songs + these
make run-touhou EXPANSIONS=$X   # open it in SameBoy
make test EXPANSIONS=$X         # also plays every song here on that ROM
```

`make run-web-touhou EXPANSIONS=$X` plays it in a browser instead, with the
engine's web player. `web/page.toml` is what the page says: that it is a Touhou
Project fan work, and the terms. The page is free, like the rest.

## Making your own expansion

Copy the layout of this folder:

```
twinoterhythm_<name>_songs/
    <stem>.py                  a score (songc; see the engine's songs/*.py)
    scenes/<stem>.asm          optional: the song's scene (engine docs/custom-scenes.md)
    scenes/<stem>/*.png        optional: its art (indexed PNGs)
    web/page.toml              optional: a web player's page (engine docs/web-player.md)
```

In `twinoterhythm/`, `make EXPANSIONS=/path/to/twinoterhythm_<name>_songs`
builds `build/twinote_rhythm_<name>.gbc`. Song names (`Song(name=...)`) must
not clash with the engine's songs.

## License

**Only our own part is open source.** See [LICENSE.md](LICENSE.md) for the
details (日本語あり).

| What | Terms |
|---|---|
| Scene code, art, charts, our own part of the scores, the web page's text and workflow, docs | [Apache License 2.0](LICENSES/Apache-2.0.txt), Copyright 2026 Yuki Hamada |
| ZUN's music (melodies, harmony, form), and everything else from the Touhou Project | © 上海アリス幻樂団. **Not under the Apache License** and not ours to license: only as the [二次創作ガイドライン](https://touhou-project.news/guideline/) allows |
| The engine, [TwinoteRhythm](https://github.com/yuuki3655/TwinoteRhythm) | a separate work, under its own license |

A score or a ROM contains the first two together, so using one means following
both.
