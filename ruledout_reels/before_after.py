"""Before and after, one over the other (the "was it worth it chat?" format). The "before" is a joke: the same thing made of paper, on a string.
   python3 before_after.py sword|dragon|eventeye|starfall|eclipse|nuke|saucer|nightops [clean]     needs CLIPS (a before and an after film, 1080x608) and GAME"""
import json, subprocess, sys
import compose
from pathlib import Path
from fan_made import SVG

HERE = Path(__file__).parent
IN, ONE, TWO = .35, 5.75, 5.15  # where the films start, then the two times they play
END = 'if yes, search up<br><b>ruledout.online</b>'
# name: file, the two films, what it says first and then, sounds as (group, take, seconds after the ability is used, loudness)
FALL = lambda t: [('imp.bonk', 0, t, .45), ('paper.rustle', 0, t + .1, .5)]
KINDS = {
    'sword': ('S1_sword', 'c_sw_%s', 'spent all day making a sword<br>fall out of a <b>galaxy</b>.<br>was it <b>worth it</b> chat?', END,
              [('whoosh', 0, .02, .4), ('riser', 4, .22, .3), ('slidewhistle', 0, .62, .3), ('imp.bonk', 0, 1.67, .5), ('imp.sword_clang', 0, 1.97, .6), ('exp.nuke', 0, 2.02, .8), ('exp.shock', 0, 2.02, .5), ('exp.rumble', 0, 2.27, .35), ('paper.rustle', 0, 3.32, .4)]),
    'dragon': ('S2_dragon', 'c_b_dragon_%s', 'our <b>dragon</b> looked a bit sad<br>so we fixed it.<br>is it <b>too much</b> chat?', 'meet him, search up<br><b>ruledout.online</b>',
               [('whoosh', 0, .1, .5), ('riser', 4, .3, .25), ('whistle', 0, .7, .2), ('whoosh', 1, .9, .5), ('exp.nuke', 0, 1.7, .7), ('exp.rumble', 0, 1.9, .4)] + FALL(3.72)),
    'eventeye': ('S3_giant_eye', 'c_b_eventeye_%s', "we wanted a <b>big eye</b><br>in the sky. i think it's<br><b>looking at us</b> chat", 'say hi to it, search up<br><b>ruledout.online</b>',
                 [('whoosh', 0, .05, .4), ('riser', 4, .3, .35), ('exp.shock', 0, 1.1, .5), ('exp.rumble', 0, 1.3, .5), ('exp.rumble', 0, 2.6, .4), ('exp.shock', 0, 4.1, .5)] + FALL(3.9)),
    'starfall': ('S4_meteor', 'c_b_starfall_%s', 'is this <b>rock</b><br>big enough chat?', 'try it, search up<br><b>ruledout.online</b>',
                 [('whoosh', 0, .05, .4), ('exp.whistle', 0, .9, .35), ('slidewhistle', 0, .8, .3), ('imp.bonk', 0, 1.77, .5), ('imp.bonk', 1, 2.27, .3), ('exp.nuke', 0, 2.6, .9), ('imp.stone_crash', 0, 2.65, .6), ('exp.rumble', 0, 2.8, .4)]),
    'eclipse': ('S5_eclipse', 'c_b_eclipse_%s', 'does the <b>eclipse</b> need<br>more effects or is this<br><b>enough</b> chat?', 'come see it, search up<br><b>ruledout.online</b>',
                [('whoosh', 0, .05, .4), ('riser', 4, .3, .3), ('exp.rumble', 0, .8, .4), ('exp.rumble', 0, 2.4, .5), ('exp.nuke', 0, 4.75, .8)] + FALL(3.9)),
    'nuke': ('S6_big_cheese', 'c_b_nuke_%s', 'we made the <b>cheese</b> bigger.<br>is it <b>too much</b><br>cheese chat?', 'come smell it, search up<br><b>ruledout.online</b>',
             [('whoosh', 0, .05, .4), ('exp.whistle', 0, .5, .35), ('exp.nuke', 0, 1.5, .9), ('exp.rumble', 0, 1.8, .5), ('imp.bonk', 0, 3.29, .5), ('paper.rustle', 0, 3.4, .4), ('fart', 0, 3.9, .3)]),
    'saucer': ('S7_aliens', 'c_b_saucer_%s', 'our <b>aliens</b> looked cheap<br>so we got better ones.<br>are they <b>scary</b> now chat?', 'come meet them, search up<br><b>ruledout.online</b>',
               [('whoosh', 0, .05, .4), ('riser', 4, .3, .25)] + [('elec.zap', i % 2, 1.2 + .45 * i, .35) for i in range(6)] + [('exp.shock', 0, 2.0, .4)] + FALL(3.6)),
    'nightops': ('S8_night_vision', 'c_b_nightops_%s', 'we made <b>night vision</b>.<br>which one is<br><b>better</b> chat?', 'come look, search up<br><b>ruledout.online</b>',
                 [('click.switch', 0, .4, .6), ('whirr', 0, .45, .3), ('paper.rustle', 0, .45, .6)] + [('gun.m4', i % 2, 1.97 + .13 * i, .3) for i in range(16)] + [('paper.rustle', 0, 4.27, .5)]),
}
KIND = next((a for a in sys.argv[1:] if a in KINDS), 'sword')
NAME, FILM, SAY, THEN, SOUNDS = KINDS[KIND]
ONE, TWO = {'dragon': (4.75, 4.4), 'eventeye': (5.2, 4.95), 'starfall': (5.0, 4.75), 'nuke': (4.9, 4.75), 'saucer': (4.75, 4.4), 'nightops': (5.2, 4.95)}.get(KIND, (ONE, TWO))  # (no waiting about once it is over)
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

PLAIN = lambda h: h.replace('<br>', ' ').replace('<b>', '').replace('</b>', '')

def stack(out):
    c = compose.CLIPS
    one = lambda n, a, d, o: f"[{n}]trim={a}:{a + d},setpts=PTS-STARTPTS[{o}]"
    f = [one(0, IN, ONE, 'a1'), one(1, IN, TWO, 'a2'), '[a1][a2]concat=n=2:v=1[b]', one(2, IN, ONE, 'c1'), one(3, IN, TWO, 'c2'), '[c1][c2]concat=n=2:v=1,split[a][q]',
         "[q]scale=3414:1920,crop=1080:1920,boxblur=28:3,eq=brightness=-.04[bg]", f'[bg][b]overlay=0:{Y1}[x];[x][a]overlay=0:{Y2}']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *sum((['-i', str(c / f'{FILM % n}.mp4')] for n in ('before', 'before', 'after', 'after')), []), '-filter_complex', ';'.join(f), '-r', '30', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', str(out)], check=True)

if __name__ == '__main__':
    clean = 'clean' in sys.argv
    stack(compose.CLIPS / f'c_stack_{KIND}.mp4')
    compose.CSS = CSS + SVG
    def overlays(reel, total, tmp):
        jobs = [('<div class="tag a"><span>before</span></div><div class="tag b"><span>after</span></div>', 0, total + 1),
                ('<div class="say"><span>%s</span></div>' % SAY, 0, TURN),
                ('<div class="say big"><span>%s</span></div>' % THEN, TURN, total + 1)]
        font = (compose.GAME / 'vendor/fonts/gaegu-700-latin.woff2').resolve().as_uri()
        for i, (h, _, _) in enumerate(jobs): (tmp / f'{i}.html').write_text(f'<style>html,body{{margin:0;background:transparent}}@font-face{{font-family:Gaegu;src:url({font})}}{compose.CSS}</style>{h}')
        (tmp / 's.js').write_text(f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});for(let i=0;i<{len(jobs)};i++){{await p.goto('file://{tmp}/'+i+'.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({{path:'{tmp}/'+i+'.png',omitBackground:true}});}}await b.close();}})()")
        subprocess.run(['node', str(tmp / 's.js')], check=True, env={**compose.os.environ, 'NODE_PATH': '/opt/node22/lib/node_modules'})
        return [(tmp / f'{i}.png', a, b) for i, (_, a, b) in enumerate(jobs)][:1 if clean else 3]
    compose.overlays = overlays
    s = []
    for o in (0, ONE):  # both films at once: the paper sword's bonk comes first, then the real one lands
        s += [(g, i, o - IN + .73 + t, v) for g, i, t, v in SOUNDS if .73 - IN + t < (ONE if not o else TWO)]
    s = [x for x in s if x[0] in compose.GROUP]
    if not clean:
        (HERE / 'timings').mkdir(exist_ok=True)
        (HERE / f'timings/{NAME}.json').write_text(json.dumps({'length': TOTAL, 'text': [{'text': PLAIN(SAY), 'from': 0, 'to': TURN}, {'text': PLAIN(THEN), 'from': TURN, 'to': TOTAL}]}, indent=1))
    compose.build(NAME + ('_clean' if clean else ''), {'cuts': [(f'c_stack_{KIND}', 0, TOTAL, {})], 'cta_at': TOTAL + 9, 'bright': True, 'captions': [], 'sfx': s}, )
