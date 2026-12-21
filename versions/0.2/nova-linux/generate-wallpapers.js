const fs=require('fs'),path=require('path');
const out=path.join(__dirname,'overlay/usr/share/nova/wallpapers');
fs.mkdirSync(out,{recursive:true});
const palettes={
  dunes:['#173d49','#467d77','#d2946d','#ffe0a2','#d58a64','#547e74','#2d5958','#102f36','#b5c9ae'],
  fjord:['#172f4d','#3d7184','#89a5ad','#e6eedc','#a6c5c0','#527b84','#28535e','#122d3b','#b4d7d2'],
  ember:['#392c40','#855c63','#d59772','#ffe3a4','#db8467','#735365','#493d50','#271f34','#d8b3a1']
};
for(const [name,p] of Object.entries(palettes)){
  const lines=(n,fn)=>Array.from({length:n},(_,i)=>'<path d="'+fn(i)+'"/>').join('');
  const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080" preserveAspectRatio="xMidYMid slice">
<defs>
 <linearGradient id="sky" x2=".8" y2="1"><stop stop-color="${p[0]}"/><stop offset=".55" stop-color="${p[1]}"/><stop offset="1" stop-color="${p[2]}"/></linearGradient>
 <radialGradient id="sun"><stop stop-color="${p[3]}"/><stop offset="1" stop-color="${p[4]}"/></radialGradient>
 <linearGradient id="ridge" x2=".3" y2="1"><stop stop-color="${p[5]}"/><stop offset="1" stop-color="${p[6]}"/></linearGradient>
 <linearGradient id="front" x2=".5" y2="1"><stop stop-color="${p[6]}"/><stop offset="1" stop-color="${p[7]}"/></linearGradient>
</defs>
<path fill="url(#sky)" d="M0 0h1920v1080H0z"/>
<circle cx="1480" cy="290" r="147" fill="url(#sun)"/>
<g fill="none" stroke="${p[3]}" stroke-opacity=".18" stroke-width="1.5">
${lines(23,i=>'M-20 '+(40+i*13)+' C 310 '+(-20+i*14)+' 560 '+(190+i*12)+' 960 '+(80+i*13)+' S 1550 '+(70+i*12)+' 1940 '+(155+i*12))}
</g>
<path fill="url(#ridge)" d="M0 512 C230 435 330 595 550 514 S 945 370 1150 470 S 1590 585 1920 408 V1080H0Z"/>
<path fill="${p[6]}" d="M0 650 C230 565 400 727 640 641 S 1020 505 1270 620 S 1650 686 1920 558 V1080H0Z"/>
<g fill="none" stroke="${p[8]}" stroke-opacity=".2" stroke-width="1.3">
${lines(17,i=>'M-20 '+(655+i*10)+' C 230 '+(570+i*10)+' 400 '+(733+i*10)+' 640 '+(647+i*10)+' S 1020 '+(511+i*10)+' 1270 '+(626+i*10)+' S 1650 '+(692+i*10)+' 1940 '+(564+i*10))}
</g>
<path fill="url(#front)" d="M0 830 C260 665 440 740 665 810 S 1090 890 1320 750 S 1680 676 1920 740 V1080H0Z"/>
<g fill="none" stroke="${p[8]}" stroke-opacity=".17" stroke-width="1.3">
${lines(28,i=>'M-20 '+(836+i*12)+' C 260 '+(671+i*12)+' 440 '+(746+i*12)+' 665 '+(816+i*12)+' S 1090 '+(896+i*12)+' 1320 '+(756+i*12)+' S 1680 '+(682+i*12)+' 1940 '+(746+i*12))}
</g>
<text x="1840" y="1010" text-anchor="end" font-family="sans-serif" font-size="24" letter-spacing="5" fill="${p[3]}" opacity=".8">NOVA DESKTOP / 0.2</text>
</svg>`;
  fs.writeFileSync(path.join(out,name+'.svg'),svg);
}
