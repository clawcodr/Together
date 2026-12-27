import os,sys,json
from pathlib import Path
S='/tmp/claude-0/s/522210031108/scratchpad/vids/M1'
os.environ['GAME']='/home/user/guest-wt';os.environ['CLIPS']=S+'/clips'
R=Path('/home/user/Together/ruledout_reels');sys.path.insert(0,str(R))
import compose,numpy as np
compose.HERE=Path(S)
CUT=18.2; IN=.1; SL=.95
f30=lambda t: round(t*30)/30
f=json.load(open(S+'/fire.json')) if os.path.exists(S+'/fire.json') else {'shots':[2.2+i*.11 for i in range(28)],'downs':[]}
SP=json.load(open(S+'/v3.json')); END=SP[-1]['t1']; CTA=f30(END+.03); TOT=f30(CTA+1.75)
_take=compose.take
def take(g,i=0): return compose.pcm(f'/home/user/guest-wt/assets/sfx/{g[1:]}.mp3').copy() if g[0]=='@' else _take(g,i)
compose.take=take
class G(dict):
    def __missing__(s,k): return (k,[0])
compose.GROUP=G(compose.GROUP)
def hit(g,i,t,gain,cut=None):
    x=take(g,i);m=np.abs(x).max(1);on=np.argmax(m>.5*m.max())/48000
    return (g,i,t-on,gain/m.max()) if cut is None else (g,i,t-on,gain/m.max(),cut)
# ---- sounds from the glass gun's own cycle
K=json.load(open(S+'/timeline.json'))['phase']
ts=np.arange(0,CUT,1/600);ph=np.interp(ts,[k[0] for k in K],[k[1] for k in K])
def at(p):
    return [(ts[i],(ph[i]-ph[i-1])*600) for i in np.where(np.diff(np.floor(ph-p))>0)[0]+1]
s=[];FAST=2.2
for n,(t,r) in enumerate(at(.335)):
    if r>=FAST: s+=[hit('gun.lmg',[0,1,3][n%3],t,.34),hit('gun.m4',n%4,t,.14)]
    else: s+=[hit('exp.shock',0,t,.34 if 6.8<t<7.6 else .09),hit('gun.lmg',2,t,.40 if 6.8<t<7.6 else .15)]
for t,r in at(.30):
    if r<FAST: s.append(hit('imp.metal',1,t,.2))
for t,r in at(.72 if 0 else .60):
    if r<FAST: s.append(hit('imp.metal',7,t,.14))
for n,(t,r) in enumerate(at(.84)):
    if r<FAST: s.append(hit('click.switch',[1,3,0][n%3],t,.22))
for t,r in at(.615):
    if r<FAST: s.append(hit('coin.drop',0,t+.35,.14 if t>11 else .08))
s+=[('whoosh',4,3.95,.22),('fire.whoosh',0,8.3,.30),('whoosh',7,9.25,.28),('whoosh',1,13.0,.2),hit('riser',4,16.6,.25),hit('whoosh',2,CUT,.5)]
# ---- first person, already loaded; the kid while the voice says what you are
STK=f30(SP[6]['words'][9][1]-.05)
SEG=[(CUT,1.75,STK-CUT),(STK+1.2,1.75+STK-CUT,TOT-STK-1.2)]
s+=[('meadow.day',0,CUT,.14,TOT-CUT),hit('imp.bonk',0,STK+.05,.2)]
for T0_,a,d in SEG:
    for i,t in enumerate(f['shots']):
        if a<=t<a+d-.05: v=.62 if T0_+t-a>END-.1 else .36; s+=[hit('gun.lmg',[0,1,3,0,3,1][i%6],T0_+t-a,.60*v),hit('gun.m4',i%4,T0_+t-a,.26*v)]
# ---- captions on the words
LINES=[[],
 [(2,'the *belt*'),(2,'feeds in'),(2,'one round'),(3,'at a time')],
 [(2,'the *bolt*'),(2,'shoves it'),(4,'out of the link'),(2,'and into'),(2,'the barrel')],
 [(2,'it *fires*'),(2,'and some'),(3,'of that *gas*'),(3,'gets pushed back'),(2,'which throws'),(2,'the *bolt*'),(1,'backwards')],
 [(3,'the empty *shell*'),(2,'flies out'),(2,'the *belt*'),(2,'moves over'),(2,'by one'),(3,'and it does'),(3,'it all again')],
 [(1,'around'),(2,'*ten times*'),(2,'a second')],
 [(1,'anyway'),(3,'we put one'),(3,'in a game'),(3,"where you're a"),(2,'_stick figure_')]]
caps=[('how does a\n*machine gun*\nwork?',0,SP[0]['t1']+.12,'say hook')]
for spec,l in zip(LINES,SP):
    k,st=0,[]
    for n,tx in spec: st.append((max(l['t0'],l['words'][k][1]-.03),tx));k+=n
    assert not spec or k==len(l['words']),(l['line'],k,len(l['words']))
    for i,(t,tx) in enumerate(st):
        e=st[i+1][0] if i+1<len(st) else (l['t1'] if l['line']<6 else CTA)
        caps.append((tx,t,e,'say '+('top' if l['line']==6 else '')))
REEL={'cuts':[('film',0,CUT),('fp',1.75,round(STK-CUT,4)),('kid',.2,1.2),('fp',round(1.75+STK-CUT,3),round(TOT-STK-1.2,4))],'voice':('how',0),'bright':True,'cta':'hi','cta_at':CTA,'captions':caps,'sfx':s}
caps=REEL['captions']=[(w,a,b,('top' if n==0 or 'top' in c else 'low')+(' alt' if n%2 else '')) for n,(w,a,b,c) in enumerate(caps)]
caps[0]=('how does a *machine gun* work?',)+caps[0][1:3]+('top wide',)
REEL['cta']='end'
from fan_made import SVG
compose.CSS=(R/'paper.css').read_text()+'.cap.wide span{white-space:normal;width:760px;font-size:118px}'+SVG
compose.HERE=R
if 'clean' in sys.argv: compose.overlays=lambda r,t,tmp:[]
if __name__=='__main__':
    print(CTA,TOT,STK,[c[0] for c in caps][-6:]);compose.build('M1_paper'+('_clean' if 'clean' in sys.argv else ''),REEL)
