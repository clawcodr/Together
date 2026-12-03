"""Beat sheet for: 'What if every time you said "bro", a new bro appeared?'

Every bro who says "bro" makes one new bro, so a group chorus doubles the count.
pops: (sec_in_beat, bro_count_after) - drives the on-screen counter, the pop SFX and the spawn animation.
voice: (sec_in_beat, speaker, text); speaker "chorus" = every bro on screen saying it together.
"""
FPS = 24

BEATS = [
    dict(shot="intro", dur=3.6, pops=[(2.6, 2)], cap="",
         voice=[(.3, "friend", "Yo! What's up?"), (2.05, "guy", "Bro.")]),
    dict(shot="two", dur=3.0, pops=[(.75, 3), (1.9, 4)], cmp="Wait. That's a new guy.", cap="",
         voice=[(.25, "bro1", "Bro?"), (1.4, "guy", "Bro!")]),
    dict(shot="circle", dur=2.6, pops=[(.75, 8), (1.85, 16)], cmp="Every bro makes a bro", cap="Bros make bros.",
         voice=[(.35, "chorus", "Bro."), (1.45, "chorus", "Brooo.")]),
    dict(shot="street_fill", dur=3.0, pops=[(.45, 32), (.9, 64), (1.35, 128), (1.8, 256), (2.25, 512)],
         cmp="A full street", cap="It's spreading.", voice=[(.1, "chorus", "Bro."), (1.2, "chorus", "Bro!")]),
    dict(shot="friend", dur=3.0, pops=[(2.35, 4096)], cmp="Bigger than a stadium crowd", cap="",
         voice=[(.2, "friend", "Everybody STOP saying—"), (1.75, "chorus", "Bro?")]),
    dict(shot="reveal", dur=2.8, pops=[(.6, 65536)], cmp="The whole city", cap="Every street. Every bro.",
         voice=[(.2, "chorus", "Brooo!")]),
    dict(shot="news", dur=4.3, pops=[(3.2, 1048576)], cmp="More bros than San Francisco", cap="",
         voice=[(.2, "anchor", "Officials urge everyone to stop saying... bro."), (3.65, "anchor", "Oh no.")]),
    dict(shot="pyramid", dur=2.8, pops=[(.9, 16777216)], cmp="Bros started stacking", cap="",
         voice=[(.3, "guy", "BROOOO!")]),
    dict(shot="plane", dur=3.7, pops=[(3.0, 268435456)], cmp="Bros at 35,000 feet", cap="",
         voice=[(.3, "pilot", "Tower... there are bros outside my window."), (2.55, "chorus", "Bro.")]),
    dict(shot="iss", dur=3.9, pops=[(3.05, 8589934592)], cmp="More bros than humans", cap="",
         voice=[(.3, "astro", "Houston, all clear up here."), (2.45, "astro", "...Bro?")]),
    dict(shot="earth", dur=2.8, pops=[(.4, 137438953472), (1.4, 2199023255552)], cmp="Earth: 100% bro",
         cap="Visible from space.", voice=[(.3, "chorus", "Bro!")]),
    dict(shot="moon", dur=3.2, pops=[(.5, 35184372088832)], cmp="The Moon is full of bros too", cap="",
         voice=[(1.1, "guy", "One small step for bro.")]),
    dict(shot="call", dur=3.6, pops=[], cmp="Then his mom called", cap="",
         voice=[(.45, "mom", "Sweetie, dinner's ready!"), (2.2, "guy", "Coming, br—")]),
    dict(shot="ending", dur=4.6, pops=[(3.05, None)], cmp="", cap="",
         voice=[(1.4, "friend", "Close one... bro.")]),
]

t0 = 0.0
count = 1
for b in BEATS:
    b["start"] = t0
    b["count0"] = count
    t0 += b["dur"]
    b.setdefault("voice", [])
    for _, c in b["pops"]:
        if c: count = c
    b["count1"] = count
TOTAL = t0
NFRAMES = sum(round(b["dur"] * FPS) for b in BEATS)


def count_at(t):
    """Bro count shown at global time t, plus seconds since the last pop (for the bump animation)."""
    c, since = 1, 99.0
    for b in BEATS:
        for dt, n in b["pops"]:
            if b["start"] + dt <= t:
                c = n if n else c
                since = t - b["start"] - dt
    return c, since


if __name__ == "__main__":
    for i, b in enumerate(BEATS):
        print(i, f"{b['start']:5.1f}", b["shot"], f"{b['count0']:,} -> {b['count1']:,}")
    print("total", TOTAL, "s", NFRAMES, "frames")
