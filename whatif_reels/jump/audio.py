"""Builds the voice + SFX mix for the jump reel.

python3 audio.py <kokoro_dir> <out_dir>   -> out_dir/mix.wav, out_dir/lines.json
"""
import json, math, os, sys
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beats import BEATS, TOTAL

SR = 24000
VOICES = {"guy": ("am_puck", 1.05), "friend": ("am_fenrir", 1.0), "neighbor": ("af_bella", 1.1),
          "pilot": ("am_michael", 1.0), "astro": ("am_eric", 0.95), "anchor": ("af_sarah", 1.0)}
RADIO = {"pilot", "astro"}
rng = np.random.default_rng(4)
N = int((TOTAL + 0.5) * SR)
voice_bus = np.zeros(N)
sfx_bus = np.zeros(N)


def add(bus, t, sig, gain=1.0):
    s = int(t * SR)
    if s >= N: return
    e = min(N, s + len(sig))
    bus[s:e] += gain * sig[: e - s]


def onepole_lp(x, fc):
    a = math.exp(-2 * math.pi * fc / SR)
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc; y[i] = acc
    return y


def lp(x, fc):  # fast vectorised-ish via FFT
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x))


def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / np.sqrt(1 + (f / hi) ** 4)) * (1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4))
    return np.fft.irfft(X, len(x))


def env(n, a=0.01, r=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)


# ---------- SFX generators
def whoosh(dur, lo=300, hi=3000, gain=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    out = np.zeros(n)
    for k in range(8):  # sweeping band
        seg = slice(k * n // 8, (k + 1) * n // 8)
        c = lo * (hi / lo) ** (k / 7)
        out[seg] = bp(noise, c * .6, c * 1.6)[seg]
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    return gain * out * e / (np.abs(out).max() + 1e-9)


def thud(size=1.0):
    n = int((0.4 + 0.6 * size) * SR); t = np.arange(n) / SR
    f = 55 + 40 * np.exp(-t * 12)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (9 - 4 * size))
    crack = lp(rng.standard_normal(n), 1500 + 2500 * size) * np.exp(-t * 25)
    return 0.9 * body + 0.5 * size * crack


def boom(dur=2.5):
    n = int(dur * SR); t = np.arange(n) / SR
    low = lp(rng.standard_normal(n), 120) * 6 * np.exp(-t * 1.4)
    crack = rng.standard_normal(n) * np.exp(-t * 18)
    rumble = lp(rng.standard_normal(n), 400) * 2 * np.exp(-t * 2.5)
    s = low + .6 * crack + rumble
    return s / np.abs(s).max()


def wind(dur, level=1.0, bright=900):
    n = int(dur * SR)
    w = lp(rng.standard_normal(n), bright)
    mod = 0.6 + 0.4 * np.sin(2 * np.pi * np.arange(n) / SR * 0.35 + rng.uniform(0, 6))
    s = w * mod
    s /= np.abs(s).max() + 1e-9
    fade = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (0.15 * SR))
    return level * s * fade


def drone(dur, f0=55):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f0 * m * t + m) / m for m in (1, 1.5, 2, 3.01))
    s *= 0.5 + 0.5 * np.sin(2 * np.pi * 0.2 * t)
    fade = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (0.2 * SR))
    return s / np.abs(s).max() * fade


def engine(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = lp(rng.standard_normal(n), 300) * 3 + 0.3 * np.sin(2 * np.pi * 110 * t) + 0.15 * bp(rng.standard_normal(n), 2000, 5000)
    fade = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (0.2 * SR))
    return s / np.abs(s).max() * fade


def tick():
    n = int(0.06 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 90)


def radio(x):
    y = bp(x, 400, 2800)
    y = np.tanh(y * 3) / 1.5
    y += 0.02 * rng.standard_normal(len(y))
    beep = np.sin(2 * np.pi * 1200 * np.arange(int(.08 * SR)) / SR) * .3
    return np.concatenate([beep, np.zeros(int(.05 * SR)), y, np.zeros(int(.05 * SR)), beep])


def tone(f, dur, decay=6.0, harm=(1,), amp=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * h * t) / (i + 1) for i, h in enumerate(harm))
    return amp * s * np.exp(-t * decay) * np.minimum(1, t / .004)


def sweep(f0, f1, dur, amp=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, np.minimum(t, dur - t) / .05)


def clang():
    return sum(tone(f, 1.2, 4 + i, amp=1 / (i + 1)) for i, f in enumerate((523, 1187, 1755, 2390, 3310)))


def pop():
    n = int(.25 * SR); t = np.arange(n) / SR
    return rng.standard_normal(n) * np.exp(-t * 60) + .6 * np.sin(2 * np.pi * 180 * t) * np.exp(-t * 30)


def swish():
    return bp(rng.standard_normal(int(.35 * SR)), 1500, 7000) * np.sin(np.pi * np.linspace(0, 1, int(.35 * SR))) ** 2


def crunch(dur=.12):
    n = int(dur * SR); t = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 1500, 9000) * (rng.random(n) < .25)
    return s * np.exp(-t * 18) * 3


def shatter():
    n = int(1.2 * SR); t = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 3000, 11000) * (rng.random(n) < .08) * np.exp(-t * 3)
    return s * 4 + sum(tone(f, 1.2, 7, amp=.15) for f in (2600, 3900, 5100))


def car_alarm(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    f = np.where((t * 4).astype(int) % 2 == 0, 950, 640)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR))
    return lp(s, 2500) * .5 * np.minimum(1, t / .05)


def crickets(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    env_ = ((t * 3.1) % 1 < .25) * (np.sin(2 * np.pi * 30 * t) > 0)
    return np.sin(2 * np.pi * 4500 * t) * env_ * .25 + np.sin(2 * np.pi * 5200 * t) * ((t * 2.3 + .4) % 1 < .2) * (np.sin(2 * np.pi * 26 * t) > 0) * .2


def birds(dur):
    out = np.zeros(int(dur * SR))
    for k in range(int(dur * 2.2)):
        s = int(rng.uniform(0, dur - .3) * SR)
        f0 = rng.uniform(2500, 4200)
        c = sweep(f0, f0 * rng.uniform(1.2, 1.6), .09, .25)
        c2 = sweep(f0 * 1.1, f0 * .9, .07, .2)
        ch = np.concatenate([c, np.zeros(int(.03 * SR)), c2])
        out[s:s + len(ch)] += ch[: len(out) - s]
    return out


def coo():
    n = int(.9 * SR); t = np.arange(n) / SR
    f = 420 + 60 * np.sin(2 * np.pi * 3 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * (.5 + .5 * np.sin(2 * np.pi * 7 * t)) * np.sin(np.pi * t / .9) * .6


def flaps(dur, rate=13):
    n = int(dur * SR); t = np.arange(n) / SR
    return lp(rng.standard_normal(n), 900) * (np.sin(2 * np.pi * rate * t) > .6) * 2


def ring(dur):
    out = np.zeros(int(dur * SR))
    notes = [880, 1109, 1319, 1109]
    for k in range(int(dur / .15)):
        s = int(k * .15 * SR)
        nt = tone(notes[k % 4], .14, 18, (1, 2, 3), .5)
        out[s:s + len(nt)] += nt[: len(out) - s]
    return out


def sting():
    out = np.zeros(int(1.6 * SR))
    for k, ch in enumerate([(392, 494, 587), (440, 554, 659), (523, 659, 784)]):
        s = int(k * .18 * SR)
        for f in ch:
            x = tone(f, 1.4 - k * .18, 2.5, (1, 2, 3, 4), .25) + tone(f / 2, 1.4 - k * .18, 3, (1, 2), .2)
            out[s:s + len(x)] += x[: len(out) - s]
    out[:int(.5 * SR)] += lp(rng.standard_normal(int(.5 * SR)), 300) * np.exp(-np.arange(int(.5 * SR)) / SR * 8) * 2
    return out


def shutter():
    n = int(.12 * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n) * (np.exp(-t * 80) + np.exp(-np.maximum(0, t - .05) * 80) * (t > .05))
    return bp(s, 1500, 8000) * 2


def chime():
    return np.concatenate([tone(1047, .25, 9, (1, 2)), tone(784, .5, 6, (1, 2))]) * .5


def ticktock(dur):
    out = np.zeros(int(dur * SR))
    for k in range(int(dur / .5)):
        x = tone(2600 if k % 2 else 2000, .05, 80, amp=.6)
        s = int(k * .5 * SR); out[s:s + len(x)] += x[: len(out) - s]
    return out


def fire_crackle(dur):
    n = int(dur * SR)
    return lp(rng.standard_normal(n), 1800) * .5 + bp(rng.standard_normal(n), 2000, 7000) * (rng.random(n) < .01) * 6


def city_amb(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    return lp(rng.standard_normal(n), 250) * .6 + birds(dur) * .5


# ---------- build
def main(kdir, out):
    k = Kokoro(os.path.join(kdir, "kokoro-v1.0.onnx"), os.path.join(kdir, "voices-v1.0.bin"))
    lines = []
    from beats import hang_time
    for bi, b in enumerate(BEATS):
        t0, D = b["start"], b["dur"]
        kind, n = b["shot"], b["n"]
        if n:
            add(sfx_bus, t0, tick(), .25)
        for (dt, who, text) in b.get("voice", []):
            v, spd = VOICES[who]
            a, sr = k.create(text, voice=v, speed=spd, lang="en-us")
            a = np.asarray(a, dtype=np.float64)
            assert sr == SR
            if who in RADIO:
                a = radio(a)
            if who == "neighbor":
                a = bp(a, 150, 6000) * 1.1
            if who == "anchor":
                a = bp(a, 120, 9000)
            a = a / (np.abs(a).max() + 1e-9) * 0.8
            add(voice_bus, t0 + dt, a)
            lines.append(dict(start=t0 + dt, end=t0 + dt + len(a) / SR, who=who, text=text))
        S = lambda dt, sig, g=1.0: add(sfx_bus, t0 + dt, sig, g)
        street_jump = lambda tj, hgt: (S(tj, whoosh(.5 + .1 * n, 250, 1500 + 400 * n), .25 + .05 * n),
                                       S(tj + hang_time(hgt) + .02, thud(min(1, n / 6)), .4 + .1 * n))
        if kind in ("intro", "street_wide", "street_low", "rim", "window", "land", "night", "epilogue", "boom", "crater"):
            S(0, city_amb(D) if kind not in ("night", "epilogue") else (crickets(D) if kind == "night" else birds(D) * .8), .35)
        if kind in ("street_wide", "street_low"):
            street_jump(.3, b["h"])
        elif kind == "rim":
            S(.05, sweep(300, 90, 1.4, .5), .5)
            S(.05, whoosh(1.4, 150, 900), .4)
            S(1.92, clang(), .55)
            S(2.62, thud(.4), .6)
        elif kind == "window":
            street_jump(.3, 4.0)
        elif kind == "pigeon":
            S(0, wind(D, .2, 700), 1)
            S(.2, whoosh(1.2, 200, 2000), .35)
            S(1.95, coo(), .7)
        elif kind == "land":
            S(0, sweep(1400, 500, .45, .3), .5)
            S(.45, thud(1.0), 1.0)
            S(.45, crunch(.3), .6)
            S(.5, lp(rng.standard_normal(int(1.5 * SR)), 500) * np.exp(-np.arange(int(1.5 * SR)) / SR * 3), .25)
        elif kind in ("reveal_city", "reveal_sky", "topdown"):
            S(0, wind(D, .35, 800), 1)
            S(.6 if kind != "reveal_sky" else 1.2, whoosh(1.6, 120, 2200), .5)
        elif kind == "filming":
            S(0, wind(D, .12, 600), 1)
            S(.1, np.concatenate([tone(1400, .08, 30), np.zeros(int(.05 * SR)), tone(1900, .1, 30)]), .5)
        elif kind == "bird":
            S(0, wind(D, .35, 800), 1)
            S(0, flaps(1.55), .35)
            S(1.55, sweep(1800, 500, .7, .25), .6)
        elif kind == "crater":
            S(0, sweep(2200, 500, .7, .35), .7)
            S(.62, whoosh(.2, 600, 6000), .6)
            S(.7, boom(2.0), .95)
            S(.75, shatter(), .35)
            S(1.3, car_alarm(D - 1.3), .22)
        elif kind == "boom":
            S(0, sweep(40, 90, .7, 1.0), .5)
            S(.7, boom(1.9), 1.0)
            S(.72, shatter(), .45)
            S(1.0, car_alarm(D - 1.0), .2)
        elif kind == "paraglider":
            S(0, wind(D, .4, 900), 1)
            S(0, flaps(D, 5) * .3, .3)
        elif kind == "skydivers":
            S(0, wind(D, .45, 1100), 1)
            S(.4, whoosh(.7, 300, 4000), .5); S(.85, whoosh(.7, 300, 4000), .4)
        elif kind == "plane":
            S(0, engine(D), .5)
        elif kind == "balloon":
            S(0, wind(D, .2, 500), 1)
            S(1.0, pop(), .9)
        elif kind == "fire":
            S(0, wind(D, .2, 500), 1)
            S(0, fire_crackle(D), .45)
        elif kind in ("reveal_space", "space", "iss", "snack", "bored", "selfie", "call", "sats", "moon_near"):
            S(0, drone(D, 55 if (n or 0) < 29 else 49), .22)
            if kind in ("reveal_space", "moon_near"):
                S(.4, whoosh(1.8, 100, 900), .25)
            if kind == "snack":
                for c in np.arange(.1, D - .1, .286):
                    S(c, crunch(), .5)
            if kind == "bored":
                S(0, ticktock(D), .4)
            if kind == "selfie":
                S(1.1, shutter(), .8)
            if kind == "call":
                S(0, ring(1.0), .45)
                S(1.0, tone(500, .2, 15, (1, 2)), .5)
            if kind == "sats":
                S(.3, chime(), .55)
        elif kind == "news":
            S(0, sting(), .55)
        elif kind == "moon_land":
            S(0, drone(D, 49), .2)
            S(1.0, whoosh(.6, 400, 4000), .35)
            S(1.6, lp(thud(1.0), 300), .9)
        elif kind == "moon_throw":
            S(0, drone(D, 49), .18)
            S(2.35, whoosh(.5, 400, 5000), .6)
            S(3.4, whoosh(1.2, 300, 7000), .7)
            S(3.45, lp(thud(.8), 250), .6)
        if kind == "epilogue":
            S(.2, sweep(2400, 500, 1.8, .35), .45)
            S(1.95, swish(), .9)
            for tb, gb in ((2.18, .5), (2.68, .35), (3.03, .2)):
                S(tb, lp(thud(.2), 1200), gb)
    # duck sfx under voice
    venv = np.convolve(np.abs(voice_bus), np.ones(2400) / 2400, "same")
    duck = 1 - 0.55 * np.clip(venv * 8, 0, 1)
    mix = voice_bus * 1.0 + sfx_bus * duck
    mix = np.tanh(mix * 1.1)
    mix = mix / np.abs(mix).max() * 0.89
    os.makedirs(out, exist_ok=True)
    sf.write(os.path.join(out, "mix.wav"), mix.astype(np.float32), SR)
    sf.write(os.path.join(out, "voices.wav"), (voice_bus / (np.abs(voice_bus).max() + 1e-9) * .89).astype(np.float32), SR)
    json.dump(lines, open(os.path.join(out, "lines.json"), "w"), indent=1)
    print("audio", TOTAL, "s,", len(lines), "lines")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
