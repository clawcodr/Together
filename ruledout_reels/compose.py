"""Cuts the Ruled Out reels: gameplay clips + on-screen captions + sound mix + a <2 s "search up ruledout.online" ending.
   python3 compose.py [reel ids...]      GAME=<game repo>  CLIPS=<dir of captured clips>
Sound: the game's own CC0 effect sprites and the original Faceless score (docs/audio-credits.md in the game repo)."""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from reels import REELS

HERE = Path(__file__).parent
GAME = Path(os.environ.get('GAME', '/home/user/ruled-out-imagination-royale'))
CLIPS = Path(os.environ.get('CLIPS', HERE / 'clips'))
SR, FPS, CTA = 48000, 30, 1.8
run = lambda *a: subprocess.run(a, check=True)

# ---------- sound ----------
_t = (GAME / 'js/sfxbanktable.js').read_text()
BANK = json.JSONDecoder().raw_decode(_t[_t.index('/*TABLE:BEGIN*/') + 15:])[0]['sprites']
GROUP = {g: (s, x['t']) for s, v in BANK.items() for g, x in v['g'].items()}
_pcm = {}
def pcm(path):
    if path not in _pcm:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], check=True, capture_output=True).stdout
        _pcm[path] = np.frombuffer(raw, np.float32).reshape(-1, 2)
    return _pcm[path]
def take(group, i=0):
    s, t = GROUP[group]
    a, n = t[i % len(t)]
    return pcm(GAME / f'assets/audio/{s}.mp3')[int(a * SR):int((a + n) * SR)].copy()
def mix(reel, total, music=True):
    out = np.zeros((int(total * SR) + SR, 2), np.float32)
    def put(x, t, gain, fade=0.02):
        a = int(max(0, t) * SR)
        x = x[:len(out) - a].copy()
        k = min(int(fade * SR), len(x) // 2)
        if k: x[-k:] *= np.linspace(1, 0, k)[:, None]
        out[a:a + len(x)] += x * gain
    for name, t0, off, dur, gain in reel.get('music', []) if music else []:
        m = pcm(GAME / f'assets/audio/music/{name}.mp3')[int(off * SR):int((off + dur) * SR)].copy()
        k = int(0.03 * SR); m[:k] *= np.linspace(0, 1, k)[:, None]
        put(m, t0, gain, 0.35)
    for s in reel['sfx']:
        g, i, t, gain = s[:4]
        x = take(g, i)
        if len(s) > 4:  # loop / cut to this long
            x = np.tile(x, (int(np.ceil(s[4] * SR / len(x))), 1))[:int(s[4] * SR)]
        put(x, t, gain, 0.06 if len(s) > 4 else 0.02)
    for g, t0, t1, every, gain in reel.get('bursts', []):  # automatic fire
        n = len(GROUP[g][1]); t = t0; i = 0
        while t < t1:
            put(take(g, i * 3 + i // n), t, gain * (0.85 + 0.3 * ((i * 7) % 5) / 5)); t += every; i += 1
    if reel.get('voice'):  # (the talking head, on top of everything)
        name, t0 = reel['voice']; v = pcm(HERE / f'voice/{name}.wav'); put(v / np.abs(v).max(), t0, 1.0)
    out = np.tanh(out * 1.15)
    return (out / max(1e-6, np.abs(out).max()) * 0.92)[:int(total * SR)]

# ---------- captions ----------
CSS = (HERE / 'captions.css').read_text()
def overlays(reel, total, tmp):
    """One transparent PNG per caption state, drawn by Chromium so emoji and strokes look native."""
    jobs = []
    for i, c in enumerate(reel['captions']):
        text, t0, t1 = c[:3]
        html = re.sub(r'(?<!\w)_(.+?)_(?!\w)', r'<i>\1</i>', re.sub(r'\*(.+?)\*', r'<b>\1</b>', text)).replace('\n', '<br>')
        jobs.append((f'<div class="cap {c[3] if len(c) > 3 else ""}"><span>{html}</span></div>', t0, t1))
    url = 'ruledout.online'
    start = reel.get('cta_at', total - CTA)
    for k in range(6):
        n = min(len(url), round(len(url) * (k + 1) / 5)); t0 = start + k * 0.09
        jobs.append((f'<div class="cta {reel.get("cta", "")}">{reel.get("cta_before", "")}<h1>search up</h1><div class="bar"><i></i><em>{url[:n]}</em>{"" if n == len(url) else "<u></u>"}</div>{reel.get("cta_after", "")}</div>', t0, total + 1 if k == 5 else t0 + 0.09))
    font = (GAME / 'vendor/fonts/gaegu-700-latin.woff2').resolve().as_uri()
    pages = [f'<style>@font-face{{font-family:Gaegu;src:url({font})}}{CSS}</style>{h}' for h, _, _ in jobs]
    for i, p in enumerate(pages): (tmp / f'{i}.html').write_text(p)
    js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});
    for(let i=0;i<{len(pages)};i++){{await p.goto('file://{tmp}/'+i+'.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({{path:'{tmp}/'+i+'.png',omitBackground:true}});}}await b.close();}})()"""
    (tmp / 'shot.js').write_text(js)
    subprocess.run(['node', str(tmp / 'shot.js')], check=True, env={**os.environ, 'NODE_PATH': '/opt/node22/lib/node_modules'})
    return [(tmp / f'{i}.png', t0, t1) for i, (_, t0, t1) in enumerate(jobs)]

# ---------- picture ----------
def layer(frames, out):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-c:v', 'qtrle', str(out)], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(f)
    p.stdin.close(); assert p.wait() == 0
    return out
def build(rid, trend=None):
    reel = trend or REELS[rid]
    total = round(sum(c[2] for c in reel['cuts']), 3)
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        import soundfile  # noqa: F401  (only to fail early with a clear message)
        soundfile.write(tmp / 'a.wav', mix(reel, total), SR)
        ov = overlays(reel, total, tmp)
        inputs, f = [], []
        for i, c in enumerate(reel['cuts']):
            name, a, dur = c[:3]; o = c[3] if len(c) > 3 else {}
            sp = o.get('speed', 1); z0, z1 = o.get('zoom', (1, 1))
            inputs += ['-i', str(CLIPS / f'{name}.mp4')]
            n = round(dur * FPS)
            z = f"{z0}+({z1}-{z0})*on/{n}"
            # punch: a small kick of zoom on the cut; shake: a hit
            f.append(f"[{i}]trim={a}:{a + dur * sp + 0.2},setpts=(PTS-STARTPTS)/{sp},fps={FPS},tpad=stop=9:stop_mode=clone,trim=end_frame={n},setpts=PTS-STARTPTS,"
                     f"zoompan=z='{z}+0.05*exp(-on/3)':x='iw/2-iw/zoom/2+{o.get('shake', 0)}*sin(on*2.1)*exp(-on/7)':y='(ih-ih/zoom)*{o.get('cy', 0.5)}+{o.get('shake', 0)}*cos(on*2.7)*exp(-on/7)':d=1:s=1080x1920:fps={FPS},"
                     f"eq=contrast=1.05:saturation=1.12:gamma={o.get('gamma', 1)},setsar=1[v{i}]")
        k = len(reel['cuts'])
        f.append(''.join(f'[v{i}]' for i in range(k)) + f'concat=n={k}:v=1[b0]')
        last = 'b0'; extra = []
        if reel.get('impact'):  # a black and white manga frame on the hit
            a = reel['impact']
            f.append(f"[b0]hue=s=0:enable='between(t,{a},{a + .3})',negate=enable='between(t,{a},{a + .1})',eq=contrast=2.2:enable='between(t,{a},{a + .3})'[bi]"); last = 'bi'
        if reel.get('flash'):  # the colours turn inside out for a moment
            a, b = reel['flash']
            f.append(f"[{last}]negate=enable='between(t,{a},{b})',hue=h=150:s=1.8:enable='between(t,{a},{b})'[fl]"); last = 'fl'
        if reel.get('blue') or reel.get('orbs'):
            import trends
            fr = trends.blue_frames(*reel['voice'], total, FPS, float(reel['blue'])) if reel.get('blue') else trends.orb_frames(total, FPS)
            extra = ['-i', str(layer(fr, tmp / 'layer.mov'))]
        f.append(f"[{last}]eq=brightness='if(gte(t,{reel.get('cta_at', total - CTA)}),{0 if reel.get('blue') or reel.get('bright') else -0.18},0)':eval=frame[{'cx' if extra else 'c0'}]")
        if extra: inputs += extra; f.append(f"[cx][{k}]overlay=eof_action=pass[c0]"); k += 1
        for j, (png, t0, t1) in enumerate(ov):
            inputs += ['-i', str(png)]
            f.append(f"[c{j}][{k + j}]overlay=enable='gte(t,{t0:.3f})*lt(t,{t1:.3f})'[c{j + 1}]")
        inputs += ['-i', str(tmp / 'a.wav')]
        out = HERE / f'{rid}.mp4'
        run('ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(f), '-map', f'[c{len(ov)}]', '-map', f'{k + len(ov)}:a',
            '-t', str(total), '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p', '-r', str(FPS),
            '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.68:level=0,aresample=48000', '-movflags', '+faststart', str(out))
        if trend:
            print(out.name, total, 's', out.stat().st_size // 1024, 'KB'); return
        # The same picture with effects only, for a trending sound added inside the app.
        soundfile.write(tmp / 'b.wav', mix(reel, total, False), SR)
        (HERE / 'for_trending_audio').mkdir(exist_ok=True)
        run('ffmpeg', '-v', 'error', '-y', '-i', str(out), '-i', str(tmp / 'b.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
            '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-shortest', '-movflags', '+faststart', str(HERE / 'for_trending_audio' / out.name))
        print(out.name, total, 's', out.stat().st_size // 1024, 'KB')

if __name__ == '__main__':
    for r in sys.argv[1:] or REELS: build(r)
