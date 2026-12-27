"""Before and after, one over the other (the "was it worth it chat?" format): the Star Splitter sword. The "before" is a joke, a paper sword on a string.
   python3 sword.py [clean]     needs CLIPS (c_sw_before.mp4, c_sw_after.mp4, 1080x608) and GAME"""
import json, subprocess, sys
import compose
from pathlib import Path
from fan_made import SVG

HERE = Path(__file__).parent
IN, ONE, TWO = .35, 5.75, 5.15  # where the films start, then the two times they play
TOTAL, TURN = ONE + TWO, ONE + .35
Y1, Y2, H = 344, 972, 608
CSS = """
.say{position:absolute;left:0;right:0;top:46px;text-align:center;white-space:nowrap;font:700 66px/1.06 Gaegu;color:#1f3f9e}
.say span,.tag span{position:relative;display:inline-block;padding:22px 52px 28px;transform:rotate(-.8deg);filter:drop-shadow(0 7px 5px rgba(20,24,50,.32))}
.say span:before,.tag span:before{content:"";position:absolute;inset:0;z-index:-1;background:#fdfcf6 linear-gradient(transparent 0 calc(100%% - 3px),#c9d6ee 0) 0 0/100%% 52px;filter:url(#torn)}
.say b{color:#d2342f;text-decoration:underline;text-decoration-thickness:7px;text-underline-offset:7px}
.say.big{top:62px;font-size:88px}
.tag{position:absolute;left:30px;font:700 58px/1 Gaegu;color:#1f3f9e}.tag span{padding:10px 30px 14px}
.tag.a{top:%dpx}.tag.b{top:%dpx;color:#d2342f}
""" % (Y1 + H - 104, Y2 + H - 104)

def stack(out):
    c = compose.CLIPS
    one = lambda n, a, d, o: f"[{n}]trim={a}:{a + d},setpts=PTS-STARTPTS[{o}]"
    f = [one(0, IN, ONE, 'a1'), one(1, IN, TWO, 'a2'), '[a1][a2]concat=n=2:v=1[b]', one(2, IN, ONE, 'c1'), one(3, IN, TWO, 'c2'), '[c1][c2]concat=n=2:v=1,split[a][q]',
         "[q]scale=3414:1920,crop=1080:1920,boxblur=28:3,eq=brightness=-.04[bg]", f'[bg][b]overlay=0:{Y1}[x];[x][a]overlay=0:{Y2}']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *sum((['-i', str(c / f'c_sw_{n}.mp4')] for n in ('before', 'before', 'after', 'after')), []), '-filter_complex', ';'.join(f), '-r', '30', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', str(out)], check=True)

if __name__ == '__main__':
    clean = 'clean' in sys.argv
    stack(compose.CLIPS / 'c_sw_stack.mp4')
    compose.CSS = CSS + SVG
    def overlays(reel, total, tmp):
        jobs = [('<div class="tag a"><span>before</span></div><div class="tag b"><span>after</span></div>', 0, total + 1),
                ('<div class="say"><span>spent all day making a sword<br>fall out of a <b>galaxy</b>.<br>was it <b>worth it</b> chat?</span></div>', 0, TURN),
                ('<div class="say big"><span>if yes, search up<br><b>ruledout.online</b></span></div>', TURN, total + 1)]
        font = (compose.GAME / 'vendor/fonts/gaegu-700-latin.woff2').resolve().as_uri()
        for i, (h, _, _) in enumerate(jobs): (tmp / f'{i}.html').write_text(f'<style>html,body{{margin:0;background:transparent}}@font-face{{font-family:Gaegu;src:url({font})}}{compose.CSS}</style>{h}')
        (tmp / 's.js').write_text(f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});for(let i=0;i<{len(jobs)};i++){{await p.goto('file://{tmp}/'+i+'.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({{path:'{tmp}/'+i+'.png',omitBackground:true}});}}await b.close();}})()")
        subprocess.run(['node', str(tmp / 's.js')], check=True, env={**compose.os.environ, 'NODE_PATH': '/opt/node22/lib/node_modules'})
        return [(tmp / f'{i}.png', a, b) for i, (_, a, b) in enumerate(jobs)][:1 if clean else 3]
    compose.overlays = overlays
    s = []
    for o in (0, ONE):  # both films at once: the paper sword's bonk comes first, then the real one lands
        k = o - IN
        s += [('whoosh', 0, k + .75, .4), ('riser', 4, k + .95, .3), ('slidewhistle', 0, k + 1.35, .3), ('imp.bonk', 0, k + 2.4, .5), ('imp.sword_clang', 0, k + 2.7, .6), ('exp.nuke', 0, k + 2.75, .8), ('exp.shock', 0, k + 2.75, .5), ('exp.rumble', 0, k + 3.0, .35), ('paper.rustle', 0, k + 4.05, .4)]
    s = [x for x in s if x[0] in compose.GROUP]
    if not clean:
        (HERE / 'timings').mkdir(exist_ok=True)
        (HERE / 'timings/S1_sword.json').write_text(json.dumps({'length': TOTAL, 'text': [{'text': 'spent all day making a sword fall out of a galaxy. was it worth it chat?', 'from': 0, 'to': TURN}, {'text': 'if yes, search up ruledout.online', 'from': TURN, 'to': TOTAL}]}, indent=1))
    compose.build('S1_sword' + ('_clean' if clean else ''), {'cuts': [('c_sw_stack', 0, TOTAL, {})], 'cta_at': TOTAL + 9, 'bright': True, 'captions': [], 'sfx': s}, )
