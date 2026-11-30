"""U.N.オーエンは彼女なのか？ (U.N. Owen Was Her?), 東方紅魔郷 Extra stage boss
theme. Composed by ZUN; a Touhou Project fan work (東方Projectの二次創作),
arranged for the Game Boy by us.

The original loops over these parts: A, 8 bars of 5/4 (3+2: the
riff, then three stabs); B, 8 bars of 4/4 (off-beat chords over a chromatic
bass); the theme, 16 bars; C, 12 bars (D minor); B again, 16 bars; one silent
2/4 bar; the theme, 16 bars. This cut leaves out C and shortens the repeats.

At 155 BPM, 226 beats, about 87 s:

    A      bars  0-7   5/4: Db Bb F x4 in 16ths on a harpsichord, then three
                       stabs on 16ths 12, 15, 18; Bb under the riff, Gb in
                       bars 4-5; the stabs Ab, Ebm6, Ab, Ebm6, Ab, D, Ab, Ebm
    B      bars  8-15  off-beat stabs on a brass over the bass
                       Bb A | C B: Db6 Db6 C6 C6 | E6 E6 Eb6 Eb6
    theme  bars 16-31  the main theme twice, on a trumpet
    B      bars 32-39  B again
    break  bar  40     2/4: silence, as in the original
    theme  bars 41-48  the theme once more
    A      bars 49-52  5/4: the riff (bars 0-3 of A)
    end    bar  53     the last Bb

Charts: the lanes follow the melody's pitch over all four buttons (low
SELECT/START, high B/A), and a phrase keeps its lanes when it comes back. The
D-pad is only a few short long notes, the UP of a statement's crash and an UP+A
at the end of an A section.
NORMAL (level 6): in A the riff in 8ths (Db F Bb: A START B, a step lower in
bars 4-5 over the Gb, under DOWN), every second bar leaning into the stabs'
dotted rhythm; in B the low chords on the beats (SELECT, START) against the
off-beat stabs (B, A or START), every beat in each 4th bar, and in every other
bar of the second B (RIGHT under its last two); the theme in 8ths, UP under the
high runs from the second statement, long notes on its peaks in the third. In
all three charts, long notes on the Db that ends a statement's first half and
on the high Bb that ends the statement.
EASY (level 3): no D-pad long notes; A's riff and the theme on the beats, the
first stab; B in three notes a bar (beats 1, 2 1/2 and 4).
HARD (level 9): A's riff in rolls of 16ths; all of B's chords and stabs; every
note of the theme. Each statement adds a layer: long notes on the peaks, then
UP and chords, then RIGHT. Chords on the stabs of A and B too; DOWN as in
NORMAL, LEFT and RIGHT in the second B.

License: our own part is under the Apache License 2.0. ZUN's composition is
not, and is not ours to license (© 上海アリス幻樂団). See LICENSE.md.
"""
from songc import Noise, Pulse, Song, Wave, WAVE_SAW, WAVE_SQUARE, WAVE_TRIANGLE
from songc.pitch import parse_pitch

song = Song(name="UNOwen", title="U.N.OWEN WAS HER", album="TOUHOU ARRANGE",
            bpm=155, level=6, meter="5/4")

# --- Voices -----------------------------------------------------------------
trumpet = Wave(pattern=WAVE_SAW, volume=1, name="trumpet")        # theme
harpsi = Wave(pattern=WAVE_SQUARE, volume=2, name="harpsichord")  # A
brass = Wave(pattern=WAVE_TRIANGLE, volume=1, name="brass")       # B
bass = Pulse(duty=1, env=0xB2, name="bass")                       # pulse 1
arp = Pulse(duty=2, env=0x63, name="arpeggio")                    # pulse 2
stab = Pulse(duty=1, env=0xA3, name="stab")
pad = Pulse(duty=2, env=0x57, name="long chord")
# the player's second sounds: B's on-beat chords and HARD's chords
chop = Pulse(duty=2, env=0x82, channel="pulse2", name="on-beat chord")
chord = Pulse(duty=1, env=0xA3, channel="pulse2", name="chord")
drums = Noise()

# --- Form: (section, bars, beats per bar) -------------------------------------
LAYOUT = [("A", 8, 5), ("B", 8, 4), ("theme", 16, 4), ("B", 8, 4), ("break", 1, 2),
          ("theme", 8, 4), ("A", 4, 5), ("end", 1, 4)]
BARS = []           # (section, index in the section, first beat, beats)
_beat = 0
for _sec, _n, _len in LAYOUT:
    for _i in range(_n):
        BARS.append((_sec, _i, _beat, _len))
        _beat += _len
END = _beat
for _sec, _i, _start, _len in BARS:             # the bar lines on the playfield
    if _i == 0 and _start > 0:
        song.meter(f"{_len}/4", beat=_start)


def spans(name):
    """(first beat, end beat) of each section called `name`."""
    out, cur = [], None
    for sec, i, start, length in BARS:
        if sec == name and i == 0:
            cur = [start, start + length]
            out.append(cur)
        elif sec == name:
            cur[1] = start + length
    return [tuple(s) for s in out]


def bar_of(beat):
    for sec, i, start, length in BARS:
        if start <= beat < start + length:
            return sec, i, start, length
    raise ValueError(beat)


# --- Harmony -----------------------------------------------------------------
TONES = {  # root first
    "Bbm": "Bb Db F", "Gb": "Gb Bb Db", "Ab": "Ab C Eb", "Ebm6": "Eb Gb C",
    "Ebm": "Eb Gb Bb", "D": "D Gb A", "Am": "A C E", "C": "C E G", "B": "B Eb Gb",
    "Eb": "Eb G Bb", "Fm": "F Ab C", "F": "F A C",
}
PC = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6,
      "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]


def name_of(p):
    """songc pitch number -> pitch name (C2 = 0)."""
    return f"{NAMES[p % 12]}{p // 12 + 2}"


def tones_from(chord, octave):
    out = []
    for t in TONES[chord].split():
        p = parse_pitch(f"{t}{octave}")
        while out and p <= out[-1]:
            p += 12
        out.append(p)
    return [name_of(p) for p in out]


def low(root):
    """A root between E2 and Eb3."""
    pc = PC[root]
    p = parse_pitch("C3") + pc
    return name_of(p - 12 if pc >= 4 else p)


def up(pitch, semis=12):
    return name_of(parse_pitch(pitch) + semis)


# A: the riff's bass, the stab chord and the stab's top note, per bar
A_BASS = ["Bb", "Bb", "Bb", "Bb", "Gb", "Gb", "Bb", "Bb"]
A_STAB = ["Ab", "Ebm6", "Ab", "Ebm6", "Ab", "D", "Ab", "Ebm"]
A_TOP = {"Ab": "Eb5", "Ebm6": "Gb5", "D": "Gb5", "Ebm": "Gb5"}
# B: two bars, two chords each; the off-beat stab's note per chord
B_CH = [("Bbm", "Am"), ("C", "B")]
B_TOP = {"Bbm": "Db6", "Am": "C6", "C": "E6", "B": "Eb6"}
B_LOW = {"Bbm": "F4", "Am": "E4", "C": "G4", "B": "Gb4"}
# the theme: 4-bar phrases; chords per bar (two: one per half bar)
THEME = [
    "Bb4/4 F5 C5 F5",
    "Db5/4 Eb5/8 F5 Eb5/4 G5",
    "Bb5/8 F5 C6 Db6 C6 Db6/16 C6 Bb5/8 Ab5",
    "F5/8 Ab5 Eb5 F5 Db5/2",
]
THEME_END = "Bb5/1"                         # the statement's peak: the high Bb
THEME8 = THEME + THEME[:3] + [THEME_END]
THEME_CH = ["Bbm", "Eb", "Bbm Ab", "Fm Bbm"]
THEME8_CH = THEME_CH + THEME_CH[:3] + ["Bbm"]


def riff_bar(i):
    s = A_TOP[A_STAB[i]]
    return "Db5/16 Bb4 F4 " * 4 + f"{s}/16 r/8 {s}/16 r/8 {s}/16 r/16"


def b_bar(i):
    c1, c2 = B_CH[i % 2]
    return f"r/8 {B_TOP[c1]} r {B_TOP[c1]} r {B_TOP[c2]} r {B_TOP[c2]}"


def melody_bar(sec, i):
    if sec == "A":
        return riff_bar(i)
    if sec == "B":
        return b_bar(i)
    if sec == "theme":
        return THEME8[i % 8]
    if sec == "break":
        return "r/2"
    return "Bb4/2 r/2"                      # end


def chords_of(sec, i):
    """The bar's chords (one or two: per half bar)."""
    if sec == "B":
        return list(B_CH[i % 2])
    if sec == "theme":
        cs = THEME8_CH[i % 8].split()
        return cs if len(cs) == 2 else cs * 2
    return ["Bbm", "Bbm"]                   # break, end (A: see A_BASS, A_STAB)


# --- Melody (the player's part) -------------------------------------------------
melody = song.part(trumpet, name="melody")
for sec, i, start, length in BARS:
    melody.at(start)
    melody.notes(melody_bar(sec, i))
NOTES = list(melody.note_list)

# B's chords on the beats, under the stabs: the player's too
chops = song.part(chop, name="on-beat chords")
for sec, i, start, length in BARS:
    if sec == "B":
        chops.at(start)
        for c in B_CH[i % 2]:
            chops.notes(f"{B_LOW[c]}/8 r {B_LOW[c]} r")
CHOPS = list(chops.note_list)

# --- Music: bass (pulse 1) -------------------------------------------------------
b1 = song.track("pulse1", bass)
for sec, i, start, length in BARS:
    b1.at(start)
    if sec == "A":                          # 8ths under the riff, then the stabs
        r, s = low(A_BASS[i]), low(TONES[A_STAB[i]].split()[0])
        b1.notes(f"{r}/8 {r} {up(r)} {r} {r} {up(r)} {s}/16 r/8 {s}/16 r/8 {s}/16 r/16")
    elif sec == "B":                        # driving octaves
        for c in chords_of(sec, i):
            r = low(TONES[c].split()[0])
            b1.notes(f"{r}/8 {up(r)} {r} {up(r)}")
    elif sec == "theme":
        for c in chords_of(sec, i):
            r = low(TONES[c].split()[0])
            b1.notes(f"{r}/8 {r} {up(r)} {r}" if i < 8 else f"{r}/8 {up(r)} {r} {up(r)}")
    elif sec == "break":
        b1.notes("r/2")
    else:
        b1.notes(f"{low('Bb')}/2 r/2")

# --- Music: chords (pulse 2) -------------------------------------------------------
p2 = song.track("pulse2", arp)
for sec, i, start, length in BARS:
    p2.at(start)
    if sec == "A":                          # rest under the riff, then the stabs
        t = tones_from(A_STAB[i], 4)[1]
        p2.use(stab)
        p2.notes(f"r/4*3 {t}/16 r/8 {t}/16 r/8 {t}/16 r/16")
    elif sec == "B":                        # the chords on the beats are the player's
        p2.rest(4)
    elif sec == "theme":
        p2.use(arp)
        for c in chords_of(sec, i):
            t1, t2, t3 = tones_from(c, 4)
            p2.notes(f"{t1}/8 {t2} {t3} {t2}" if i < 8 else f"{t1}/16 {t2} {t3} {up(t1)} " * 2)
    elif sec == "break":
        p2.notes("r/2")
    else:
        p2.use(pad)
        p2.notes(f"{tones_from('Bbm', 4)[1]}/2 r/2")

# --- Music: drums -----------------------------------------------------------------
A_DRUM = "k/8 h k h k h c/8. s/8. s/8"
A_DRUM_C = "c/8 h k h k h c/8. s/8. s/8"
B_DRUM = "k/8 h s h k k s h"
B_DRUM_C = "c/8 h s h k k s h"
FILL = "k/8 h s h s/16 s t t t t s s"
DRIVE = "k/8 o s o k o s o"
DRIVE_C = "c/8 o s o k o s o"
d = song.track("noise", drums)
for sec, i, start, length in BARS:
    d.at(start)
    last = i == [n for s, n, _ in LAYOUT if s == sec][0] - 1
    if sec == "A":
        d.notes(A_DRUM_C if i % 4 == 0 else A_DRUM)
    elif sec == "B":
        d.notes(FILL if last else B_DRUM_C if i % 4 == 0 else B_DRUM)
    elif sec == "theme":
        d.notes(FILL if i % 8 == 7 else DRIVE_C if i % 4 == 0 else DRIVE)
    elif sec == "break":                    # the original's silent 2/4 bar
        d.notes("r/2")
    else:
        d.notes("c/2 r/2")

# --- Charts -------------------------------------------------------------------------
# Lanes: L T B A = SELECT START B A, low to high: they follow the melody's
# pitch. No SELECT or START twice within 14 frames (0.6 beats).
LANES = {"L": "SELECT", "T": "START", "B": "B", "A": "A"}
PARTNER = {"B": "A", "A": "B"}

# The theme, per bar of a statement: a lane per note. `-X`: HARD only (an auto
# note elsewhere); `X*`: a long note from the chart's `holds_from`th statement
# on; `X!`: always a long note.
THEME_KEYS = [
    "L B* T B*",
    "L T B T A*",
    "T L B A B A -B T L",
    "T B L T L!",
    "T A* B A*",
    "L T B T A*",
    "T L B A B A -B T L",
    "A!",
]
END_KEYS = "B!"
UP_BARS = (2, 6)                # the high runs: UP held

# A: the riff's 16ths a chart plays, with lanes by pitch (Db Bb F: A B T, or
# B T L in bars 4-5, over the Gb bass), then the three stabs. EASY: the beats.
# NORMAL: 8ths, or 8ths that lean into the stabs' dotted rhythm. HARD: rolls.
A_HIGH = {"Db": "A", "Bb": "B", "F": "T"}
A_LOW = {"Db": "B", "Bb": "T", "F": "L"}
RIFF = ("Db", "Bb", "F")                    # by 16th, in turn
A_EASY = (0, 4, 8)
A_LEAN, A_RUN = (0, 2, 4, 6, 9), (0, 2, 4, 6, 8, 10)
A_LEAN_HARD, A_RUN_HARD = (0, 1, 2, 3, 6, 7, 8, 9), (0, 1, 2, 4, 6, 7, 8, 10)
STAB_SUBS = (12, 15, 18)
# per bar: does it run (or lean), and the stabs' lanes (higher stabs higher)
A_BARS = [
    (False, "B B B"), (True, "A A A"), (False, "B B B"), (True, "T B A"),
    (False, "A A A"), (True, "B B A"), (False, "B B B"), (True, "T B UP+A"),
]
A_SHORT = [0, 1, 2, 7]                      # the last A plays these bars
A_CHORD_BARS = (1, 5, 7)                    # HARD: chords on the last two stabs

# B: the low chords on the beats and the stabs between them, per pair of bars:
# (lanes of the four chords, lanes of the four stabs). The last bar of a
# section runs up into what follows.
B_KEYS = [("L L L L", "B B T T"), ("L L T T", "A A B B")]
B_LAST = ("L L L T", "A A B A")


def bar_info(beat):
    sec, i, start, _ = bar_of(beat)
    return sec, i, start


def is_first(beat, name):
    """Is this beat in the first section called `name`?"""
    return beat < spans(name)[0][1]


def a_index(beat):
    _, i, _ = bar_info(beat)
    return i if is_first(beat, "A") else A_SHORT[i]


def b_row(beat):
    _, i, _ = bar_info(beat)
    return B_LAST if i == 7 else B_KEYS[i % 2]


def voice_of(n):
    sec = bar_of(n.beat)[0]
    return {"A": harpsi, "B": brass}.get(sec, trumpet)


# The theme's statements: (first beat) of each. UP with a crash on it.
STATEMENTS = [s + 32 * k for s, e in spans("theme") for k in range(round((e - s) / 32))]


def statement_of(beat):
    """(statement number, bar in it) of a theme beat."""
    k = max(x for x, s in enumerate(STATEMENTS) if s <= beat)
    return k, int((beat - STATEMENTS[k]) // 4)


def theme_tokens():
    """{the theme's and the last note: their key token}."""
    out, last = {}, None
    for n in NOTES:
        sec, i, start = bar_info(n.beat)
        if sec == "end":
            out[id(n)] = END_KEYS
        elif sec == "theme":
            row = THEME_KEYS[i % 8].split()
            bar_notes = [m for m in NOTES if bar_of(m.beat)[2] == start and bar_of(m.beat)[0] == sec]
            assert len(row) == len(bar_notes), (i, row)
            out[id(n)] = row[bar_notes.index(n)]
    return out


TOKENS = theme_tokens()


def chart_note(c, n, combo):
    """Chart melody note `n`; a combo of None leaves it to the game."""
    c.from_track(melody, lambda _: combo, start=n.beat, end=n.end, voice=voice_of(n))


def chord_below(n):
    """The chord tone 3 to 9 semitones under theme note `n`."""
    sec, i, start, _ = bar_of(n.beat)
    pcs = {PC[t] for t in TONES[chords_of(sec, i)[int(n.beat - start >= 2)]].split()}
    return next((p for p in range(n.value - 3, n.value - 10, -1) if p % 12 in pcs), None)


def keys_of(combo):
    """A key token's keys, with the D-pad of a combination: ("B", "LEFT+B")."""
    if "+" in combo:
        d, _, b = combo.partition("+")
        return f"{d}+{LANES[b]}" if b in LANES else combo
    return LANES[combo]


def build(c, *, level_easy=False, hard=False, holds_from=99, up_from=99, chords_from=99):
    """`level_easy`: the beats (and the long notes) only. `hard`: every note,
    rolls, chords. `holds_from`: the first statement with the starred long
    notes. `up_from`: the first statement with UP held on its high runs.
    `chords_from`: the first with HARD's chords."""
    placed = []                                     # (n, lane) of the theme's notes
    held = []                                       # (lane, start, end) of long notes
    for n in NOTES:
        sec, i, start = bar_info(n.beat)
        pos = round((n.beat - start) * 4)           # 16ths in the bar
        combo = None
        if sec == "A":
            b = a_index(n.beat)
            run, stabs = A_BARS[b]
            if pos in STAB_SUBS:
                stab = stabs.split()[STAB_SUBS.index(pos)]
                if not level_easy or pos == 12:
                    combo = keys_of(stab)
            elif pos < 12:
                if level_easy:
                    use = A_EASY
                elif hard:
                    use = A_RUN_HARD if run else A_LEAN_HARD
                else:
                    use = A_RUN if run else A_LEAN
                lanes = A_LOW if b in (4, 5) else A_HIGH
                if pos in use:
                    combo = LANES[lanes[RIFF[pos % 3]]]
            chart_note(c, n, combo)
        elif sec == "B":
            stab = (pos - 2) // 4                   # 0-3: the off-beat stabs
            row = b_row(n.beat)[1].split()
            if not level_easy or stab == 1:
                combo = LANES[row[stab]]
            chart_note(c, n, combo)
        else:
            tok = TOKENS[id(n)]
            only_hard = tok.startswith("-")
            tok = tok.lstrip("-")
            star, hold = tok.endswith("*"), tok.endswith("!")
            lane = LANES[tok.rstrip("*!")]
            k, b = statement_of(n.beat) if sec == "theme" else (0, 0)
            if (only_hard and not hard) or (level_easy and n.beat % 1 and n.beats < 1):
                chart_note(c, n, None)
            elif hold or (star and k >= holds_from):
                # let go a little early: the same button may come next
                beats = n.beats - (0.5 if hold and sec == "theme" else 0.25 if star else 0)
                v = voice_of(n)
                c.hold(lane, beat=n.beat, beats=beats, sound=v(n.value, beats=n.beats))
                chart_note(c, n, None)              # heard through the hold
                placed.append((n, lane))
                held.append((lane, n.beat, n.beat + beats))
            else:
                chart_note(c, n, lane)
                placed.append((n, lane))
    for n in CHOPS:
        sec, i, start = bar_info(n.beat)
        k = round(n.beat - start)                   # the beat, 0-3
        lows = b_row(n.beat)[0].split()
        if level_easy:
            combo = k in (0, 3)
        elif hard or i % 4 == 3 or (not is_first(n.beat, "B") and i % 2):
            combo = True                            # a chord on every beat
        else:
            combo = k in (0, 2)
        c.from_track(chops, lambda _: LANES[lows[k]] if combo else None,
                     start=n.beat, end=n.end)
    for beat in STATEMENTS:
        c.tap("UP", beat=beat, sound=drums("crash", beats=2))
        s = statement_of(beat)[0]
        if s >= up_from:
            for b in UP_BARS:
                c.hold("UP", beat=beat + 4 * b, beats=3.5)
    if not hard:
        return
    # HARD's chords: two stabs a bar in A, the highest stab of each chord in
    # B's odd bars, the theme's quarter notes on the big buttons
    for n in NOTES:
        sec, i, start = bar_info(n.beat)
        pos = round((n.beat - start) * 4)
        if sec == "A" and pos in (15, 18):
            b = a_index(n.beat)
            lane = A_BARS[b][1].split()[STAB_SUBS.index(pos)].split("+")[-1]
            if b in A_CHORD_BARS and lane in PARTNER:
                p = tones_from(A_STAB[i], 4)[1]
                c.note(PARTNER[lane], n.beat, chord(p, beats=0.5))
        elif sec == "B" and i % 2 and pos in (6, 14):
            lane = b_row(n.beat)[1].split()[(pos - 2) // 4]
            ch = B_CH[i % 2][0 if pos < 8 else 1]
            c.note(PARTNER[lane], n.beat, chord(tones_from(ch, 5)[1], beats=0.25))
    for n, lane in placed:
        sec, i, start = bar_info(n.beat)
        if (sec == "theme" and statement_of(n.beat)[0] >= chords_from
                and lane in PARTNER and n.beats >= 1):
            p, other = chord_below(n), PARTNER[lane]
            near = any(m is not n and abs(m.beat - n.beat) < 0.5 and l == other
                       for m, l in placed)
            if p and not near and not any(x == other and s <= n.beat < e for x, s, e in held):
                c.note(other, n.beat, chord(name_of(p), beats=1))


# D-pad long notes, short and few: (section, which, first bar, direction, bars)
def hold_bars(c, name, which, first, direction, bars):
    s, _ = spans(name)[which]
    start = [st for sec, i, st, l in BARS if st >= s and sec == name][first]
    end = [st + l for sec, i, st, l in BARS if st >= s and sec == name][first + bars - 1]
    c.hold(direction, beat=start, beats=end - start - 0.5)


# --- NORMAL (level 6) --------------------------------------------------------------
build(song.chart, holds_from=2, up_from=1)
hold_bars(song.chart, "A", 0, 4, "DOWN", 2)
hold_bars(song.chart, "B", 1, 6, "RIGHT", 2)

# --- EASY (level 3) ----------------------------------------------------------------
easy = song.chart_for("easy", level=3)
build(easy, level_easy=True)

# --- HARD (level 9) ----------------------------------------------------------------
hard = song.chart_for("hard", level=9)
build(hard, hard=True, holds_from=0, up_from=1, chords_from=1)
hold_bars(hard, "A", 0, 4, "DOWN", 2)
hold_bars(hard, "B", 1, 2, "LEFT", 2)
hold_bars(hard, "B", 1, 6, "RIGHT", 2)
hold_bars(hard, "theme", 1, 4, "RIGHT", 2)
