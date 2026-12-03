"""Beat sheet + real physics for: 'What if every jump was twice as high?'

Jump n reaches apex height h_n = 0.5 m * 2^(n-1). Real inverse-square gravity, no air drag.
"""
import math

FPS = 24
GM = 3.986004418e14       # Earth, m^3/s^2
R = 6.371e6               # Earth radius, m
MOON_DIST = 3.844e8       # m
SOUND = 343.0             # m/s


def height(n):
    return 0.5 * 2 ** (n - 1)


def takeoff_speed(h):
    return math.sqrt(2 * GM * (1 / R - 1 / (R + h)))


def hang_time(h):
    """Radial Kepler fall: time to rise R -> R+h, doubled."""
    rmax = R + h
    x = R / rmax
    t_up = math.sqrt(rmax ** 3 / (2 * GM)) * (math.sqrt(x * (1 - x)) + math.acos(math.sqrt(x)))
    return 2 * t_up


def time_to(r_target, h):
    """Time from the surface up to distance r_target from Earth's center on a jump with apex h."""
    rmax = R + h
    f = lambda x: math.sqrt(rmax ** 3 / (2 * GM)) * (math.sqrt(x * (1 - x)) + math.acos(math.sqrt(x)))
    return f(R / rmax) - f(min(1.0, r_target / rmax))


def fmt_h(h):
    if h < 1000:
        return f"{h:g} m"
    km = h / 1000
    return f"{km:,.0f} km" if km >= 10 else f"{km:,.3g} km"


def fmt_t(t):
    if t < 60:
        return f"{t:.1f} s" if t < 10 else f"{t:.0f} s"
    if t < 3600:
        return f"{t/60:.0f} min"
    if t < 86400 * 2:
        return f"{t/3600:.1f} hours"
    return f"{t/86400:.1f} days"


def fmt_v(v):
    if v < SOUND:
        return f"{v * 3.6:,.0f} km/h"
    return f"Mach {v / SOUND:,.1f}"


# Each beat: n (jump number or None), seconds, shot type, comparison line, caption, voice lines.
# Voice: (start_sec_in_beat, speaker, text). Shot types are directed in scene.py (camera + gags).
BEATS = [
    dict(n=None, dur=3.6, shot="intro", cmp="", cap="",
         voice=[(0.25, "friend", "Bet you can't even touch the rim."), (2.35, "guy", "Watch this.")]),
    dict(n=1,  dur=1.9, shot="street_wide", cmp="A normal jump", cap="Jump 1. Totally normal."),
    dict(n=2,  dur=1.9, shot="street_low", cmp="A box jump", cap="Jump 2. Gym bros nod."),
    dict(n=3,  dur=2.8, shot="rim", cmp="Touches the rim", cap="He touched the rim.",
         voice=[(1.55, "friend", "Okay... that's kinda crazy.")]),
    dict(n=4,  dur=2.7, shot="window", cmp="Second-floor window", cap="The neighbor saw everything.",
         voice=[(1.15, "neighbor", "Excuse me?!")]),
    dict(n=5,  dur=2.6, shot="pigeon", cmp="Rooftop height", cap="The pigeon is concerned."),
    dict(n=6,  dur=2.7, shot="land", cmp="Landing = falling 5 floors", cap="His knees filed a complaint.",
         voice=[(1.5, "guy", "I'm good. I'm good.")]),
    dict(n=7,  dur=2.6, shot="reveal_city", cmp="A 10-story building", cap="He's above the streetlights now."),
    dict(n=8,  dur=2.3, shot="filming", cmp="Hang time: 7 seconds", cap="His friend started filming."),
    dict(n=9,  dur=2.2, shot="topdown", cmp="Above most of the skyline", cap="",
         voice=[(0.3, "friend", "Bro! Come down!")]),
    dict(n=10, dur=2.3, shot="bird", cmp="Above the whole skyline", cap="A bird reconsiders its life choices."),
    dict(n=11, dur=2.8, shot="crater", cmp="Landing at 360 km/h", cap="The city sends him a bill."),
    dict(n=12, dur=2.9, shot="reveal_sky", cmp="Hang time: 29 seconds", cap="",
         voice=[(0.25, "guy", "I can see my house!")]),
    dict(n=13, dur=2.1, shot="paraglider", cmp="Paraglider altitude", cap="Paragliders are filing complaints."),
    dict(n=14, dur=2.3, shot="skydivers", cmp="Skydivers jump from here", cap="He jumped UP to here."),
    dict(n=15, dur=2.6, shot="boom", cmp="Takeoff faster than sound", cap="Sonic boom. Every. Single. Jump."),
    dict(n=16, dur=3.5, shot="plane", cmp="Above airliners", cap="",
         voice=[(0.35, "pilot", "Tower... there's a guy outside my window. He's waving.")]),
    dict(n=17, dur=1.9, shot="balloon", cmp="Weather balloon height", cap="The sky is turning black."),
    dict(n=18, dur=2.1, shot="fire", cmp="His shoes are on fire", cap="Air friction is not a joke."),
    dict(n=19, dur=2.6, shot="reveal_space", cmp="Past the edge of space", cap="Technically an astronaut now."),
    dict(n=20, dur=1.4, shot="space", cmp="Almost space-station height", cap=""),
    dict(n=21, dur=3.1, shot="iss", cmp="Above the space station", cap="",
         voice=[(0.4, "astro", "Houston... we have a jumper.")]),
    dict(n=22, dur=1.8, shot="snack", cmp="Hang time: 18 minutes", cap="Enough time for a snack."),
    dict(n=23, dur=1.7, shot="bored", cmp="Hang time: 28 minutes", cap="He's bored."),
    dict(n=24, dur=3.0, shot="news", cmp="Earth starts looking round", cap="",
         voice=[(0.3, "anchor", "Breaking news. Local man... still going up.")]),
    dict(n=25, dur=1.9, shot="selfie", cmp="Earth fits in one photo now", cap="His phone still has full signal."),
    dict(n=26, dur=2.0, shot="call", cmp="Almost GPS-satellite height", cap="Mom calls. He declines."),
    dict(n=27, dur=1.8, shot="sats", cmp="Past GPS satellites", cap="Google Maps: \"Recalculating.\""),
    dict(n=28, dur=2.7, shot="night", cmp="Hang time: almost a day", cap="",
         voice=[(0.5, "friend", "Bro's been gone all day.")]),
    dict(n=29, dur=1.8, shot="moon_near", cmp="A third of the way to the Moon", cap=""),
    dict(n=30, dur=1.9, shot="moon_near", cmp="Takeoff: 11 km/s", cap="That's basically escape velocity."),
    dict(n=31, dur=4.4, shot="moon_land", cmp="Farther than the Moon (384,400 km)", cap="So he lands on the Moon.",
         voice=[(2.4, "guy", "One small step for man...")]),
    dict(n=32, dur=5.0, shot="moon_throw", cmp="Moon gravity is 1/6th", cap="",
         voice=[(0.35, "guy", "Tell him I touched the rim.")]),
    dict(n=None, dur=5.2, shot="epilogue", cmp="", cap="",
         voice=[(3.6, "friend", "...Show-off.")]),
]

# Fill computed stats
t0 = 0.0
for b in BEATS:
    b["start"] = t0
    t0 += b["dur"]
    if b["n"]:
        h = height(b["n"])
        b["h"] = h
        if b["n"] <= 31:
            b["v"] = takeoff_speed(h)
            b["hang"] = hang_time(h)
            b["big"] = fmt_h(h)
            b["sub"] = f"HANG TIME {fmt_t(b['hang']).upper()}  ·  TAKEOFF {fmt_v(b['v']).upper()}"
            if b["n"] == 31:
                b["sub"] = f"REACHES THE MOON IN {fmt_t(time_to(MOON_DIST, h)).upper()}  ·  TAKEOFF {fmt_v(b['v']).upper()}"
        else:
            b["big"] = "∞"
            b["sub"] = "ESCAPES THE MOON"
TOTAL = t0

if __name__ == "__main__":
    for b in BEATS:
        if b["n"]:
            print(f"#{b['n']:2d} {b['big']:>12}  {b['sub']}  | {b['cmp']}")
    print("total", TOTAL, "s", int(TOTAL * FPS), "frames")
