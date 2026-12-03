"""Voice + SFX mix for the bro reel (reuses the jump reel's synth SFX).

python3 audio.py <kokoro_dir> <out_dir>   -> out_dir/mix.wav, out_dir/lines.json
"""
import importlib.util, json, math, os, sys
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from beats import BEATS, TOTAL

spec = importlib.util.spec_from_file_location("jaudio", os.path.join(HERE, "..", "jump", "audio.py"))
J = importlib.util.module_from_spec(spec); spec.loader.exec_module(J)
SR = J.SR
lp, bp, env, whoosh, thud, boom, wind, drone, engine, radio, tone, sweep, pop, swish, chime, ring, sting, city_amb, crickets = (
    J.lp, J.bp, J.env, J.whoosh, J.thud, J.boom, J.wind, J.drone, J.engine, J.radio, J.tone, J.sweep, J.pop, J.swish,
    J.chime, J.ring, J.sting, J.city_amb, J.crickets)

VOICES = {"guy": ("am_puck", 1.05), "friend": ("am_fenrir", 1.0), "bro1": ("am_liam", 1.0), "anchor": ("am_onyx", 1.18),
          "pilot": ("am_michael", 1.12), "astro": ("am_eric", .95), "mom": ("af_heart", 1.05)}
RADIO = {"pilot", "astro"}
CHORUS_VOICES = ["am_adam", "am_echo", "am_liam", "am_onyx", "am_puck", "am_fenrir", "am_michael", "am_eric", "bm_george",
                 "bm_lewis", "bm_daniel", "am_santa"]
rng = np.random.default_rng(9)
N = int((TOTAL + 1.0) * SR)
vbus, sbus = np.zeros(N), np.zeros(N)


def add(bus, t, sig, gain=1.0):
    s = int(t * SR)
    if s >= N or s + len(sig) <= 0: return
    if s < 0: sig, s = sig[-s:], 0
    e = min(N, s + len(sig))
    bus[s:e] += gain * sig[: e - s]


def resample(x, f):
    """Pitch/speed shift by factor f (>1 = higher & shorter)."""
    idx = np.arange(0, len(x) - 1, f)
    return np.interp(idx, np.arange(len(x)), x)


def norm(a, peak=.8):
    return a / (np.abs(a).max() + 1e-9) * peak


def reverb(x, wet=.35):
    out = x.copy()
    for d, g in ((.029, .5), (.047, .42), (.071, .35), (.113, .28), (.167, .2), (.241, .14)):
        k = int(d * SR)
        out[k:] += wet * g * x[:-k]
    return out


def smack():
    n = int(.12 * SR); t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 900, 7000) * np.exp(-t * 45)
    return norm(x + .6 * thud(.15)[:n], .9)


def murmur(dur, size):
    """Crowd walla: many detuned formant-ish noise voices."""
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for k in range(10):
        f = rng.uniform(300, 900)
        am = .5 + .5 * np.sin(2 * np.pi * rng.uniform(2, 5) * t + rng.uniform(0, 6))
        x += bp(rng.standard_normal(n), f * .7, f * 1.5) * am
    x = lp(x, 2500) * min(1, .25 + .15 * math.log10(max(size, 1)))
    return norm(x, .5) * np.minimum(1, t / .3) * np.minimum(1, (dur - t) / .3)


def main(kdir, out):
    k = Kokoro(os.path.join(kdir, "kokoro-v1.0.onnx"), os.path.join(kdir, "voices-v1.0.bin"))
    avail = set(k.get_voices())
    cvoices = [v for v in CHORUS_VOICES if v in avail]
    cache = {}

    def say(text, voice, speed=1.0):
        key = (text, voice, speed)
        if key not in cache:
            a, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
            assert sr == SR
            cache[key] = np.asarray(a, np.float64)
        return cache[key]

    def chorus(text, size):
        """Everybody on screen says it. size = how many bros (sets how many layered voices)."""
        nv = int(min(36, 3 + 5 * math.log2(max(size, 2))))
        L = int(1.6 * SR)
        mixd = np.zeros(L)
        for i in range(nv):
            a = say(text, cvoices[i % len(cvoices)], rng.uniform(.95, 1.1))
            a = resample(norm(a), rng.uniform(.88, 1.14))
            o = int(rng.uniform(0, .09 + .02 * math.log2(max(size, 2))) * SR)
            e = min(L, o + len(a))
            mixd[o:e] += a[: e - o] * rng.uniform(.6, 1.0)
        mixd = reverb(mixd, .25 + .03 * math.log2(max(size, 2)))
        return norm(mixd, .85)

    lines = []
    for bi, b in enumerate(BEATS):
        t0, D, kind = b["start"], b["dur"], b["shot"]
        S = lambda dt, sig, g=1.0: add(sbus, t0 + dt, sig, g)
        on_screen = b["count0"]
        for (dt, who, text) in b["voice"]:
            if who == "chorus":
                a = chorus(text, on_screen)
            else:
                v, spd = VOICES[who]
                a = norm(say(text, v, spd))
                if who in RADIO: a = norm(radio(a))
                if who == "mom": a = norm(bp(a, 300, 3400))
                if who == "anchor": a = norm(bp(a, 120, 9000))
                if text.endswith("br—"):          # cut off by the hand over his mouth
                    a = a[: int(.62 * SR)] * np.minimum(1, (int(.62 * SR) - np.arange(int(.62 * SR))) / 600)
            add(vbus, t0 + dt, a)
            lines.append(dict(start=t0 + dt, end=t0 + dt + len(a) / SR, who=who, text=text))
        # pops: a bright pop + rising sparkle; bigger counts add weight
        for dt, c in b["pops"]:
            S(dt, pop(), .9)
            S(dt, sweep(700, 2400, .18, .5), .35)
            if c and c >= 512:
                S(dt - .25, whoosh(.4, 300, 5000), .5)
                S(dt, thud(.6), .55)
            if c and c >= 65536:
                S(dt, boom(1.6), .45)
            S(dt + .12, chime(), .25)
        # ambience
        if kind in ("intro", "two", "circle"):
            S(0, city_amb(D), .32)
        if kind in ("street_fill", "friend", "reveal", "call"):
            S(0, city_amb(D), .2)
            S(0, murmur(D, b["count1"]), .55 if kind != "call" else .3)
        if kind == "reveal":
            S(0, wind(D, .3, 800), 1); S(.8, whoosh(1.6, 120, 2200), .5)
        if kind == "pyramid":
            S(0, murmur(D, 1e7), .6); S(0, wind(D, .25, 900), 1)
            S(.95, reverb(murmur(1.4, 1e8), .5), .5)
        if kind == "news":
            S(0, sting(), .5)
        if kind == "plane":
            S(0, engine(D), .5)
        if kind in ("iss", "earth", "moon"):
            S(0, drone(D, 55 if kind != "moon" else 49), .22)
        if kind == "earth":
            S(.2, whoosh(2.0, 100, 900), .25)
        if kind == "moon":
            S(.35, lp(thud(.9), 300), .7)
            for k2 in range(16):
                S(.5 + rng.uniform(0, .5), lp(thud(.2), 260), .2)
        if kind == "call":
            S(0, ring(.42), .4)
            S(2.77, smack(), .9)
        if kind == "ending":
            S(0, crickets(D), .25)
            S(2.45, sweep(300, 1200, .5, .35), .4)
            S(3.05, boom(1.6), .9)
            S(3.08, chorus("BRO!", 1e9), .9)
    vbus_ = vbus
    venv = np.convolve(np.abs(vbus_), np.ones(2400) / 2400, "same")
    duck = 1 - 0.5 * np.clip(venv * 8, 0, 1)
    mix = vbus_ * 1.0 + sbus * duck
    mix = np.tanh(mix * 1.1)
    mix = mix / np.abs(mix).max() * 0.89
    os.makedirs(out, exist_ok=True)
    sf.write(os.path.join(out, "mix.wav"), mix.astype(np.float32), SR)
    json.dump(lines, open(os.path.join(out, "lines.json"), "w"), indent=1)
    for L in lines:
        print(f"{L['start']:6.2f}-{L['end']:6.2f} {L['who']:7s} {L['text']}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
