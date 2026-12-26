"""Reels that copy a trend's whole format, timed to that trend's sound. python3 trends.py [ids]
   Same cut format as reels.py, plus: voice (voice/<name>.wav, start), blue (the talking head, lip-synced to it), orbs, impact (manga flash)."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from pathlib import Path
from PIL import Image
HERE = Path(__file__).parent
CLIPS = Path(os.environ.get('CLIPS', HERE / 'clips'))
TRENDS = {
    # Blue Gigabart: one POV line, uncut gameplay, the blue guy asking far too politely.
    'T1_blue_guy_dragon': {
        'cuts': [('s_ride', 0.0, 14.1, {'speed': .915})], 'voice': ('dragon', .15), 'blue': True, 'cta': 'hi',
        'captions': [('POV: your friend asking you\nto try his game AGAIN', 0, 15, 'pov')],
        'sfx': [('roar.dragon', 0, 1.6, .3), ('fire.whoosh', 0, 3.0, .35), ('fire.whoosh', 1, 4.2, .3), ('exp.boom', 3, 4.6, .25), ('roar.dragon', 1, 7.2, .25), ('fire.whoosh', 2, 9.0, .25)]},
    'T2_blue_guy_helicopter': {
        'cuts': [('f_piles', 0.75, 12.3)], 'voice': ('climb', .15), 'blue': True, 'cta': 'hi',
        'captions': [('POV: the most polite guy\nin your squad', 0, 15, 'pov')],
        'sfx': [('exp.boom', 2, 3.3, .35), ('exp.debris', 0, 4.2, .3), ('exp.boom', 5, 6.0, .4), ('warcry', 0, 1.0, .15)], 'bursts': [('gun.m4', 7.3, 9.6, .09, .1), ('gun.m4', 10.2, 12.2, .09, .1)]},
    # Gojo's Hollow Purple: blue orb, red orb, they merge at 6 s, manga impact at 12.3 s.
    'T3_hollow_purple': {
        'cuts': [('g_purple', 0, 14.7)], 'orbs': True, 'impact': 12.27, 'cta': 'end',
        'captions': [('he said he learned this\nfrom anime 💀', 0, 6.0, 'pov')],
        'sfx': [('spell.cast', 0, 1.0, .5), ('spell.cast', 0, 2.1, .5), ('riser', 0, 4.6, .5), ('imp.quake', 1, 6.1, .6), ('drone', 0, 6.6, .4), ('riser', 1, 10.6, .5), ('exp.nuke', 1, 12.27, 1.0), ('exp.shock', 0, 12.3, .8)]},
    # What's your wish for 2027: he poses for 6 s, hard cut to "me:".
    'T4_wish_for_2027': {
        'cuts': [('g_wish', 0, 6.0), ('s_ride', 1.9, 5.4, {'shake': 12})], 'cta': 'end',
        'captions': [('“what’s your wish for 2027?”', 0, 6.0, 'line'), ('me:', 6.0, 9.6, 'line')],
        'sfx': [('imp.splat', 1, 4.0, .6), ('roar.dragon', 0, 6.0, 1.0), ('fire.whoosh', 0, 6.7, .9), ('exp.boom', 3, 7.6, .7), ('fire.whoosh', 1, 8.2, .7)]},
    # In this town: the cuts land on each "huss".
    'T5_me_and_my_bros': {
        'cuts': [('g_me', 0.2, 3.27), ('s_ground', 2.75, 1.16, {'shake': 14}), ('h_giant', 2.2, 1.17, {'shake': 14, 'gamma': 1.9, 'zoom': (1.15, 1.25)}), ('f_stand', 2.8, 1.13, {'shake': 14}),
                 ('g_me', 2.6, .74), ('s_ground', 3.4, .33, {'shake': 14}), ('k_titan', 2.4, .3, {'shake': 14}), ('f_stand', 4.0, 1.9, {'shake': 14})], 'cta': 'end',
        'captions': [("In this town everybody's\neasy except me and my bros", 0, 3.27, 'line'), ('1. Huss', 3.27, 4.43, 'line'), ('2. Huss', 4.43, 5.6, 'line'), ('3. Huss', 5.6, 6.73, 'line'), ('and together', 6.73, 7.47, 'line'), ('HUSS', 7.47, 7.8, 'line'), ('HUSS', 7.8, 8.1, 'line'), ('HUSS', 8.1, 8.2, 'line')],
        'sfx': [('roar.dragon', 0, 3.27, .8), ('imp.stomp', 1, 4.43, 1.0), ('roar.big', 0, 5.6, .8), ('fire.whoosh', 0, 7.47, .7), ('imp.stomp', 1, 7.8, .9), ('roar.big', 2, 8.1, .9)]},
}
W, H = 1080, 1920

def blue_params(voice, start, total, fps):
    """How he acts, frame by frame: his mouth follows the voice, he nods on loud words, and in every pause he turns to stare at you."""
    a, sr = sf.read(HERE / f'voice/{voice}.wav')
    n = round(total * fps); win = int(.05 * sr)
    seg = [a[max(0, int((i / fps - start) * sr)):][:win] if 0 <= i / fps - start < len(a) / sr else a[:0] for i in range(n)]
    env = np.array([np.sqrt((x ** 2).mean()) if len(x) else 0 for x in seg]); env /= np.percentile(env[env > .01], 90)
    hiss = np.array([np.abs(np.diff(x)).mean() / (np.abs(x).mean() + 1e-4) if len(x) > 1 else 0 for x in seg])  # s, t, ee: a wide, nearly closed mouth
    talk = np.convolve(env > .08, np.ones(9) / 9, 'same') > .25
    o = w = y = r = pi = 0; out = []
    for i in range(n):
        t = i / fps; e = min(1.15, env[i])
        want = 0 if e < .07 else e * (.45 if hiss[i] > .75 else .95)
        o += (want - o) * (.75 if want > o else .5)
        w += ((1 if hiss[i] > .75 else -.6 if e > .5 and int(t * 5) % 3 == 0 else .1) - w) * .35
        y += (((-.3 + .07 * np.sin(t * 1.3)) if talk[i] else .03) - y) * (.1 if talk[i] else .16)
        r += ((min(1, max(0, e - .45) * 1.7) if talk[i] else .75) - r) * .14
        pi += ((.09 * o if talk[i] else -.02) - pi) * .25
        k = t % 2.7; blink = max(0, 1 - abs(k - 2.55) / .09)
        out.append({'o': round(float(o), 3), 'w': round(float(w), 3), 'b': round(max(blink, .14 + .06 * np.sin(t)), 3), 'r': round(float(r), 3), 'y': round(float(y), 4), 'p': round(float(pi), 4), 't': round(float(.05 * np.sin(t * 1.1 + 1)), 4)})
    return out

def blue_frames(voice, start, total, fps, k=1):
    """The blue guy over the bottom left. Drawn once by blue_guy/head3d.js (about a second a frame) and kept in CLIPS/blue_<voice>."""
    d = CLIPS / f'blue_{voice}'; ps = blue_params(voice, start, total, fps); d.mkdir(exist_ok=True)
    (d / 'params.json').write_text(json.dumps(ps))
    if len(list(d.glob('*.png'))) < len(ps):
        env = {**os.environ, 'NODE_PATH': os.environ.get('NODE_PATH', '/opt/node22/lib/node_modules')}
        for p in [subprocess.Popen(['node', str(HERE / 'blue_guy/head3d.js'), str(d / 'params.json'), str(d), '540', '820'], env={**env, 'STEP': '2', 'OFF': str(k)}) for k in range(2)]: assert p.wait() == 0
    s = 705 * k / 540; size = (round(705 * k), round(820 * s))
    for i in range(len(ps)):
        im = Image.open(d / f'{i:04d}.png').convert('RGBa').resize(size, Image.LANCZOS)
        f = Image.new('RGBa', (W, H)); f.paste(im, (round(-85 * k), H - size[1]))
        yield f.convert('RGBA').tobytes()

def orb_frames(total, fps):
    """The trend's filter: a blue and a red orb that spin together into purple, just before the game's own black sun takes over."""
    yy, xx = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32)
    def glow(f, x, y, r, c, k):
        d = np.hypot(xx - x / 2, yy - y / 2) / (r / 2)
        core = np.clip(1.15 - d * 2.6, 0, 1); halo = np.exp(-(d * 1.05) ** 2) * .95; ring = np.exp(-((d - 1.25) / .05) ** 2) * .8
        al = np.clip((core + halo + ring) * k, 0, 1)
        col = np.array(c, np.float32)[None, None] * (1 - core[..., None]) + 255 * core[..., None]
        na = al + f[..., 3] * (1 - al); f[..., :3] = np.where(na[..., None] > 0, (col * al[..., None] + f[..., :3] * (f[..., 3] * (1 - al))[..., None]) / np.maximum(na, 1e-5)[..., None], 0); f[..., 3] = na
    ease = lambda k: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, k)))
    cx, cy = 540, 600
    for i in range(round(total * fps)):
        t = i / fps; f = np.zeros((H // 2, W // 2, 4), np.float32)
        if .9 < t < 7.1:
            join = ease((t - 4.2) / 1.9); ang = 9 * join * join; R = 270 * (1 - join); p = 1 + .07 * np.sin(t * 17)
            if t < 6.15:
                glow(f, cx - R * np.cos(ang), cy - R * np.sin(ang) + 14 * np.sin(t * 2.2), 120 * ease((t - .9) / .25) * p + 1, (20, 90, 255), 1)
                if t > 2: glow(f, cx + R * np.cos(ang), cy + R * np.sin(ang) + 14 * np.sin(t * 2.2 + 2), 120 * ease((t - 2) / .25) * p + 1, (255, 20, 40), 1)
            if t > 5.8: glow(f, cx, cy, (90 + 330 * ease((t - 5.8) / .7)) * p, (160, 40, 255), ease((t - 5.8) / .2) * (1 - ease((t - 6.5) / .6)))
        f[..., 3] *= 255
        yield Image.fromarray(np.clip(f, 0, 255).astype(np.uint8), 'RGBA').resize((W, H), Image.BILINEAR).tobytes()

if __name__ == '__main__':
    import compose
    for r in sys.argv[1:] or TRENDS: compose.build(r, TRENDS[r])
