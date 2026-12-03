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
          "pilot": ("am_michael", 1.0), "astro": ("am_eric", 0.95)}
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


# ---------- build
def main(kdir, out):
    k = Kokoro(os.path.join(kdir, "kokoro-v1.0.onnx"), os.path.join(kdir, "voices-v1.0.bin"))
    lines = []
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
            a = a / (np.abs(a).max() + 1e-9) * 0.8
            add(voice_bus, t0 + dt, a)
            lines.append(dict(start=t0 + dt, end=t0 + dt + len(a) / SR, who=who, text=text))
        # per shot sfx
        if kind == "street":
            from beats import hang_time
            t_air = min(b["hang"], D - .85)
            add(sfx_bus, t0 + .3, whoosh(.5 + .1 * n, 250, 1500 + 400 * n), .25 + .05 * n)
            add(sfx_bus, t0 + .35 + t_air, thud(min(1, n / 6)), .4 + .1 * n)
            add(sfx_bus, t0, wind(D, .05), 1)
        elif kind == "apex_city":
            add(sfx_bus, t0, whoosh(D, 200, 2500), .35)
            add(sfx_bus, t0, wind(D, .25, 700), 1)
        elif kind == "crater":
            add(sfx_bus, t0, whoosh(.6, 600, 6000), .6)
            add(sfx_bus, t0 + .55, boom(2.0), .95)
        elif kind in ("apex_sky", "apex_plane"):
            add(sfx_bus, t0, wind(D, .45 if n < 17 else .25, 900 if n < 17 else 500), 1)
            if n == 15:
                add(sfx_bus, t0 + .05, boom(1.8), .9)
            if kind == "apex_plane":
                add(sfx_bus, t0, engine(D), .5)
        elif kind.startswith("space"):
            add(sfx_bus, t0, drone(D, 55 if n < 29 else 49), .22)
            add(sfx_bus, t0, whoosh(D, 100, 600), .08)
        elif kind == "moon_land":
            add(sfx_bus, t0, drone(D, 49), .2)
            add(sfx_bus, t0 + 1.0, whoosh(.6, 400, 4000), .35)
            add(sfx_bus, t0 + 1.6, lp(thud(1.0), 300), .9)
        elif kind == "moon_jump":
            add(sfx_bus, t0, drone(D, 49), .18)
            add(sfx_bus, t0 + 2.55, whoosh(1.2, 300, 7000), .7)
            add(sfx_bus, t0 + 2.6, lp(thud(.8), 250), .6)
        elif kind == "intro":
            add(sfx_bus, t0, wind(D, .05), 1)
            # basketball dribbles
            for dt in np.arange(0.1, 1.9, .42):
                add(sfx_bus, t0 + dt, lp(thud(.15), 900), .35)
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
