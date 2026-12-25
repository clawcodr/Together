// The blue guy: an original ink-cartoon stick kid in the style of the blue flat-top meme. Mouth 0..4, eyes open/half/shut.
const {chromium}=require('playwright');
const M=[ // mouth shapes (closed .. wide), jaw drop
 {d:0, p:'M452 838 Q520 822 612 836'},
 {d:10,o:[530,842,70,13]},{d:26,o:[528,850,72,28]},{d:46,o:[526,860,70,48]},{d:20,o:[534,850,40,32]}];
const svg=(m,e)=>{const k=M[m],j=k.d;
const head=`M250 330 L262 700 Q268 ${840+j*.4} 372 ${962+j} L452 ${1026+j} Q540 ${1052+j} 640 ${1016+j} Q716 ${980+j} 742 ${880+j*.7} L764 700 Q776 610 756 520 L752 330 Z`;
return `<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1500" viewBox="0 0 1000 1500"><defs>
<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#0b2bd0"/><stop offset=".45" stop-color="#2f6bff"/><stop offset=".78" stop-color="#4f97ff"/><stop offset="1" stop-color="#1846e8"/></linearGradient>
<linearGradient id="n" x1="0" x2="1"><stop offset="0" stop-color="#071a92"/><stop offset=".6" stop-color="#2457f0"/><stop offset="1" stop-color="#0c2cc4"/></linearGradient>
<linearGradient id="h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a3fd0"/><stop offset="1" stop-color="#0a1470"/></linearGradient><clipPath id="c"><path d="${head}"/></clipPath></defs>
<g stroke="#0a0c22" stroke-width="13" stroke-linejoin="round" stroke-linecap="round">
<path d="M330 880 Q352 1200 318 1520 L664 1520 Q640 1200 660 940 Z" fill="url(#n)"/>
<path d="M430 1120 Q470 1290 440 1510 M584 1110 Q560 1290 584 1510" fill="none" stroke-width="7" opacity=".55"/>
<path d="M262 560 Q196 520 200 604 Q206 690 268 694 Z" fill="#1c4cf0"/><path d="M246 590 Q222 584 230 632" fill="none" stroke-width="7"/>
<path d="${head}" fill="url(#g)"/>
<g clip-path="url(#c)" stroke="none">
 <path d="M250 640 Q330 760 352 ${900+j} L460 ${1040+j} L240 1100 Z" fill="#0a22a8" opacity=".55"/>
 <path d="M700 640 Q640 760 690 ${880+j} L770 900 L790 600 Z" fill="#0a22a8" opacity=".35"/>
 <path d="M352 ${880+j} Q410 ${800+j*.3} 440 ${862+j*.6} Q520 ${905+j} 622 ${862+j*.6} Q650 ${806+j*.3} 706 ${884+j} Q700 ${1010+j} 540 ${1060+j} Q400 ${1040+j} 352 ${880+j}Z" fill="#081a80" opacity=".62"/>
 <path d="M430 800 Q530 758 634 800 Q622 822 530 806 Q446 822 430 800Z" fill="#081a80" opacity=".7"/>
 <path d="M640 640 Q720 610 736 660 Q700 700 650 690Z" fill="#8fc2ff" opacity=".55"/><path d="M330 650 Q380 620 420 660 Q390 700 340 700Z" fill="#8fc2ff" opacity=".4"/>
</g>
<path d="M236 356 L228 120 L282 172 L306 92 L362 160 L398 78 L452 152 L496 70 L546 150 L598 76 L640 158 L696 92 L716 170 L772 122 L768 360 Q730 318 690 356 Q640 306 590 350 Q540 300 490 348 Q430 304 380 352 Q310 314 236 356Z" fill="url(#h)"/>
<path d="M306 110 L322 300 M398 96 L404 290 M496 90 L494 288 M598 96 L590 290 M696 110 L676 300" fill="none" stroke-width="6" opacity=".45"/>
<g><path d="M356 548 Q414 514 474 552 Q420 ${e==2?566:592} 356 548Z" fill="#fff" stroke-width="9"/><path d="M572 552 Q632 514 694 546 Q634 ${e==2?564:592} 572 552Z" fill="#fff" stroke-width="9"/>
${e<2?`<circle cx="430" cy="556" r="${e?12:15}" fill="#0a0c22" stroke="none"/><circle cx="648" cy="556" r="${e?12:15}" fill="#0a0c22" stroke="none"/><circle cx="435" cy="550" r="5" fill="#fff" stroke="none"/><circle cx="653" cy="550" r="5" fill="#fff" stroke="none"/>`:''}
<path d="M352 ${e?552:546} Q414 ${e==2?562:e?532:514} 476 552 L478 520 Q414 480 350 520Z" fill="#1b49ea" stroke-width="9"/><path d="M570 552 Q632 ${e==2?562:e?532:514} 698 ${e?550:544} L700 516 Q634 480 568 520Z" fill="#1b49ea" stroke-width="9"/></g>
<path d="M330 494 Q400 440 486 486 L484 512 Q400 474 332 516Z" fill="#0a1470"/><path d="M562 486 Q640 440 722 490 L720 512 Q640 474 564 512Z" fill="#0a1470"/>
<path d="M524 520 Q540 640 566 706 Q580 744 530 744 Q496 750 478 724" fill="none" stroke-width="11"/>
${k.o?`<ellipse cx="${k.o[0]}" cy="${k.o[1]}" rx="${k.o[2]}" ry="${k.o[3]}" fill="#150a2c"/>${k.o[3]>12?`<path d="M${k.o[0]-k.o[2]*.72} ${k.o[1]-k.o[3]*.62} Q${k.o[0]} ${k.o[1]-k.o[3]*1.15} ${k.o[0]+k.o[2]*.72} ${k.o[1]-k.o[3]*.62} L${k.o[0]+k.o[2]*.66} ${k.o[1]-k.o[3]*.2} L${k.o[0]-k.o[2]*.66} ${k.o[1]-k.o[3]*.2}Z" fill="#fff" stroke="none"/>`:''}`:`<path d="${k.p}" fill="none" stroke-width="13"/>`}
<path d="M476 ${884+j} Q530 ${900+j} 588 ${884+j}" fill="none" stroke-width="8" opacity=".6"/><path d="M536 ${960+j} L538 ${1000+j}" stroke-width="8" opacity=".6"/>
</g></svg>`;};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1000,height:1500}});
for(let m=0;m<5;m++)for(let e=0;e<3;e++){await p.setContent('<style>body{margin:0;background:transparent}</style>'+svg(m,e));await p.screenshot({path:`m${m}e${e}.png`,omitBackground:true});}await b.close();})();
