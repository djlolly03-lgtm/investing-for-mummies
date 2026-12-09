const W=1080,H=1920;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const eo=x=>1-Math.pow(1-clamp(x),3), ei=x=>Math.pow(clamp(x),3), eio=x=>{x=clamp(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const eob=(x,s=1.4)=>{x=clamp(x);const c=s+1;return 1+c*Math.pow(x-1,3)+s*Math.pow(x-1,2)};
const lerp=(a,b,u)=>a+(b-a)*u;
const $=id=>document.getElementById(id);
const show=(id,on)=>{$(id).style.display=on?'block':'none'};
const px=v=>v+'px';
// ---------------------------------------------------------------- the dot
let DOT={on:false};
function dot(o){DOT=Object.assign({on:true,sx:1,sy:1,bx:0,by:0,c:'#2a9d8f'},o)}
function drawDot(){const e=$('dotel');if(!DOT.on){e.setAttribute('rx',0);e.setAttribute('ry',0);return}
  e.setAttribute('cx',DOT.x);e.setAttribute('cy',DOT.y);e.setAttribute('rx',Math.max(0,DOT.r*DOT.sx));e.setAttribute('ry',Math.max(0,DOT.r*DOT.sy));e.setAttribute('fill',DOT.c);
  $('mbg').setAttribute('stdDeviation',`${DOT.bx.toFixed(1)} ${DOT.by.toFixed(1)}`)}
function squash(u,amt=0.45,dur=0.16){if(u<0||u>dur)return{sx:1,sy:1};const k=Math.sin(Math.PI*u/dur)*amt;return{sx:1+k*1.1,sy:1-k}}
function stretch(v,k=1/2600){const s=1+Math.min(0.7,Math.abs(v)*k);return{sx:1/Math.sqrt(s),sy:s}}
function anchor(el){const m=el.querySelector('.mk');if(!m)return null;const r=m.getBoundingClientRect();const fs=parseFloat(getComputedStyle(el).fontSize);
  return{x:r.left+fs*0.19,y:r.bottom-fs*0.13,r:fs*0.095}}
function setText(el,txt){el.textContent=txt;const m=document.createElement('span');m.className='mk';el.appendChild(m)}
function typed(el,txt,t,t0,t1){const n=Math.round(clamp((t-t0)/(t1-t0))*txt.length);setText(el,txt.slice(0,n));return n}
// the dot as a cursor while typing (hovering, smaller) and as the period once the line lands
function cursorOrPeriod(a,t,tLand,amt=0.35){if(t<tLand)return{x:a.x,y:a.y-a.r*2.2,r:a.r*0.8};return{x:a.x,y:a.y,r:a.r,...squash(t-tLand,amt,0.14)}}
// ---------------------------------------------------------------- timeline: every cue is a detected hit in the track
const DROPS=[0.20,0.44,0.97,1.21,1.46], VALS=[10,25,50,100,150,200];
const T={bead:1.70,burst:1.94,flood:2.05,shrink:2.19,land:2.44,hop:2.94,hopLand:3.18,toType:3.44,
  l1:[3.50,3.80,3.92],l2:[4.00,4.36,4.44],l3:[4.50,4.84,4.92],out:5.42,
  list:5.93,jump:8.94,apex:9.20,land2:9.45,bounces:[9.45,9.70,9.95,10.20],ledge:10.20,swell:10.44,cards:10.70,
  plainLand:11.20,CT:[11.46,12.47,12.97,13.47,13.97,14.47],
  HEAD:14.97,ST:[15.80,16.47,17.11,17.73,18.23],toWall:18.98,WT:[19.48,20.24,20.99,21.74,22.24],half:22.74,shrinkCard:24.25,mosaic:24.50,
  mline:25.00,next:[25.50,25.90,26.01],name:27.39,nameLand:28.01,role:28.52,url:28.78,end:29.30,logo:29.81,total:32.4};
// ---------------------------------------------------------------- the counter
let CTR=null;
function buildCounter(){
  const g=document.createElement('canvas').getContext('2d');g.font='700 330px Lora';
  const dw=Math.max(...'0123456789'.split('').map(d=>g.measureText(d).width))*0.98;
  for(let j=0;j<3;j++){const k=$('k'+j);let h='<div>&nbsp;</div>';for(let i=0;i<40;i++)h+=`<div>${i%10}</div>`;k.innerHTML=h;$('c'+j).style.width=px(dw)}
  const pw=g.measureText('+').width;$('plus').style.width=px(pw);
  // right edge fixed so the plus never moves: "200+" starts at x=90
  const right=W-(90+3*dw+pw);$('ctr').style.right=px(right);
  // the plus's ink: scan a canvas for its top and centre
  const c=document.createElement('canvas');c.width=600;c.height=600;const q=c.getContext('2d');q.fillStyle='#fff';q.fillRect(0,0,600,600);q.fillStyle='#000';q.font='700 330px Lora';q.textBaseline='top';q.fillText('+',100,100);
  const d=q.getImageData(0,0,600,600).data;let top=600,bot=0,l=600,r=0;for(let y=0;y<600;y++)for(let x=0;x<600;x++)if(d[(y*600+x)*4]<128){top=Math.min(top,y);bot=Math.max(bot,y);l=Math.min(l,x);r=Math.max(r,x)}
  const plusLeft=W-right-pw;
  CTR={dw,pw,right,px:plusLeft+(l+r)/2-100,ptop:520+(top-100)+ (330-330)/2,pcy:520+((top+bot)/2-100),pbar:(r-l)};
  // correct for the line box: the glyph is drawn with textBaseline top in both, so offsets match within a few px
}
const digs=v=>{const s=String(v).padStart(3,' ');return s.split('').map(c=>c===' '?-1:+c)};
const idx=d=>d<0?0:1+d;
function counter(t){
  // which transition are we in
  let k=-1;for(let i=0;i<DROPS.length;i++)if(t>=DROPS[i])k=i;
  const from=digs(VALS[Math.max(0,k)]),to=digs(VALS[k+1]||VALS[VALS.length-1]);
  const cur=digs(VALS[k+1>0?k+1:0]);
  for(let j=0;j<3;j++){let pos,vel=0;
    if(k<0){pos=idx(digs(VALS[0])[j])}
    else{const H=DROPS[k],stop=H+[0.13,0.165,0.2][j];const a=idx(digs(VALS[k])[j]),bd=digs(VALS[k+1])[j];
      if(digs(VALS[k])[j]<0&&bd<0){pos=0}
      else{let b=idx(bd);while(b-a<10)b+=10;const p=u=>a+(b-a)*eob(clamp(u),1.1);const u=(t-H)/(stop-H);pos=u>=1?idx(bd):p(u);vel=u<1?(p(u)-p(u-1/(60*(stop-H))))*60:0}}
    $('k'+j).style.transform=`translateY(${-pos*330}px)`;$('cbg'+j).setAttribute('stdDeviation',`0 ${Math.min(46,Math.abs(vel)*330/170).toFixed(1)}`);$('k'+j).style.filter=`url(#cb${j})`;
    // hundreds column: zero width until it is needed, grows as its digit spins in
    if(j===0){let w=CTR.dw;if(k<2)w=0;else if(k===2)w=CTR.dw*eio((t-(DROPS[3]-0.22))/0.2);$('c0').style.width=px(w)}}
  // the plus: each drop cranks it a quarter turn and presses it down
  let ang=0,dy=0,sy=1;for(let i=0;i<DROPS.length;i++){if(t>=DROPS[i]){const u=(t-DROPS[i])/0.22;ang+=90*eob(u,1.6);if(u<1){dy=20*Math.sin(Math.PI*clamp(u/0.7));sy=1-0.1*Math.sin(Math.PI*clamp(u/0.7))}}}
  $('plus').style.transform=`translateY(${dy}px) rotate(${ang}deg) scaleY(${sy})`;
}
// the falling drop and its splash
function teardrop(r){return `M0,${-2.3*r} C${0.5*r},${-1.3*r} ${r},${-0.45*r} ${r},${0.12*r} A${r} ${r} 0 0 1 ${-r},${0.12*r} C${-r},${-0.45*r} ${-0.5*r},${-1.3*r} 0,${-2.3*r} Z`}
function rnd(i){const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)}
function drops(t){const g=$('dropg1'),sp=$('splash');g.style.display='none';let html='';const R=34,FALL=0.24;
  const tx=CTR.px,ty=CTR.ptop;
  for(let i=0;i<DROPS.length;i++){const Hh=DROPS[i];
    if(t>=Hh-FALL&&t<Hh){const u=(t-(Hh-FALL))/FALL;const y=lerp(ty-640,ty-R*0.15,u*u);const v=2*640*u/FALL;const s=1+Math.min(0.55,v/6000);
      g.style.display='block';g.setAttribute('transform',`translate(${tx},${y}) scale(${1/Math.sqrt(s)},${s})`);$('dropp').setAttribute('d',teardrop(R));
      const hl=$('droph');hl.setAttribute('cx',-0.34*R);hl.setAttribute('cy',-0.05*R);hl.setAttribute('rx',0.2*R);hl.setAttribute('ry',0.36*R);$('mbg').setAttribute('stdDeviation',`0 ${Math.min(10,v/700).toFixed(1)}`)}
    // splash: a crown of droplets thrown up and out, then falling
    const q=t-Hh;if(q>=0&&q<0.42){for(let j=0;j<7;j++){const a=(-90+(j-3)*24+(rnd(i*13+j)-0.5)*14)*Math.PI/180;const sp0=520+rnd(i*7+j)*520;
        const x=tx+Math.cos(a)*sp0*q,y=ty+Math.sin(a)*sp0*q+0.5*4200*q*q;const rr=(4+rnd(i*5+j)*6)*(1-q/0.42);html+=`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${rr.toFixed(1)}" fill="#3aaed0" opacity="${(1-q/0.42).toFixed(2)}"/>`}}
    // impact: the drop flattens across the top of the plus and is soaked up (the last one rebounds into a bead)
    if(q>=0&&q<0.1&&i<DROPS.length-1){const u=q/0.1;dot({x:tx,y:ty+2,r:R*(1-u),sx:1.9-0.6*u,sy:0.45,c:'#2a9db8'})}
  }
  sp.innerHTML=html;
  // the fifth drop rebounds, then sits on the plus as a bead
  const L=DROPS[4];if(t>=L&&t<T.burst){const q=t-L;let y=ty-R*0.9,o={x:tx,r:R*1.1,c:'#2a9d8f'};
    if(q<0.08){o.sx=1.9-0.9*(q/0.08);o.sy=0.45+0.55*(q/0.08);o.y=ty+2}
    else if(t<T.bead){const u=(t-(L+0.08))/(T.bead-L-0.08);o.y=y-110*Math.sin(Math.PI*u);Object.assign(o,stretch(110*Math.PI/(T.bead-L)*Math.cos(Math.PI*u)))}
    else{o.y=y;Object.assign(o,squash(t-T.bead,0.4,0.16))}
    dot(o)}
}
// ---------------------------------------------------------------- content
const ITEMS=['Mutual funds','SIPs','Stocks','Gold','Retirement','Tax','Insurance','Budgeting','Spotting scams',"Kids' money",'Corporate workshops','Wealth Conversations'];
const STAGES=['Scared','Curious','Learning','Investing','Confident'];
const CAPS=['my book','jargon, decoded','jargon, decoded','jargon, decoded','11 classroom games','11 classroom games','11 classroom games','11 classroom games','11 classroom games','11 classroom games'];
function cardHTML(k){
  if(k===0)return `<div class="card" style="left:0;top:-60px;width:900px;height:720px;box-shadow:0 30px 60px rgba(0,0,0,.35)"><img src="assets/book_crop.jpg" style="object-position:50% 50%"></div>`;
  const SP=[['SIP','a fixed amount, every month,<br>on autopilot.'],['NAV','the price of one unit<br>of a fund.'],['Compounding','your returns start<br>earning returns.']];
  if(k<=3){const [w,d]=SP[k-1];return `<div class="card" style="left:0;top:40px;width:900px;height:520px;background:#fbfdfc">
   <div style="position:absolute;left:0;top:0;width:12px;height:520px;background:#2a9d8f"></div>
   <div style="position:absolute;left:64px;top:70px;font-family:Nunito;font-weight:800;font-size:22px;letter-spacing:5px;color:#5a7d8a">JARGON → PLAIN</div>
   <div style="position:absolute;left:64px;top:118px;font-family:Lora;font-weight:700;font-size:92px;color:#1a3a5c">${w}</div>
   <div style="position:absolute;left:64px;top:250px;font-family:Nunito;font-weight:600;font-size:40px;line-height:1.25;color:#1a3a5c">= ${d}</div></div>`}
  return `<div class="card" style="left:0;top:40px;width:900px;height:520px;background:#0f2238"><img src="assets/screens/${ASSETS.screens[k-4]}"></div>`;
}
const CARDS=[];let LAST={x:540,y:1680,r:9};
// ---------------------------------------------------------------- face wall
const NS=[2,4,8,16,32,64,128,200];const CMAP=[0,1,3,4,6,8],WMAP=[0,1,3,5,7];let tileEls=[];
function buildTiles(){const t=$('tiles');for(let i=0;i<240;i++){const d=document.createElement('div');d.className='tile';d.style.display='none';const im=document.createElement('img');im.src='assets/faces/'+ASSETS.faces[i%ASSETS.faces.length];d.appendChild(im);t.appendChild(d);tileEls.push(d)}}
function wall(k){const N=NS[k];const cols=Math.max(1,Math.round(Math.sqrt(N*W/H)));const rows=Math.ceil(N/cols);const gap=k<3?10:6;
  const tw=(W-gap*(cols+1))/cols,th=(H-gap*(rows+1))/rows;const cells=[];
  for(let r=0;r<rows;r++)for(let c=0;c<cols;c++)cells.push({x:gap+c*(tw+gap),y:gap+r*(th+gap),w:tw,h:th});return{cells}}
function halftone(p,fade){const c=$('half'),g=c.getContext('2d');g.clearRect(0,0,W,H);
  const cell=24,R=p*1500;for(let y=cell/2;y<H;y+=cell)for(let x=cell/2;x<W;x+=cell){const d=Math.hypot(x-W/2,(y-H/2));
    const ring=Math.exp(-Math.pow((d-R)/230,2)),base=0.06+0.08*Math.max(0,1-d/1200);const i=clamp(base+ring*0.9)*fade;
    const sz=4+16*i;g.fillStyle=`rgba(189,233,228,${(0.25+0.75*i)*fade})`;g.fillRect(x-sz/2,y-sz/2,sz,sz)}}
function buildMosaic(){const m=$('mosaic');const cw=330,ch=440,gap=24,cols=5,rows=7;let i=0;
  for(let r=0;r<rows;r++)for(let c=0;c<cols;c++){const [kind,f]=ASSETS.mix[i%ASSETS.mix.length];i++;const d=document.createElement('div');d.className='mcard';
    d.style.left=px((c-(cols-1)/2)*(cw+gap)-cw/2);d.style.top=px((r-(rows-1)/2)*(ch+gap)-ch/2);d.style.width=px(cw);d.style.height=px(ch);
    const im=document.createElement('img');im.src=`assets/${kind}/${f}`;d.appendChild(im);m.appendChild(d)}}
const stepAt=(arr,t)=>{let k=-1;for(let i=0;i<arr.length;i++)if(t>=arr[i])k=i;return k};
// ---------------------------------------------------------------- master
function seek(t){
  ['s1','s2','s3','s4','s6','s7','s8','s10','s11','s12'].forEach(id=>show(id,false));show('flood',false);
  DOT={on:false};$('vbg').setAttribute('stdDeviation','0 0');$('tbg').setAttribute('stdDeviation','0 0');$('mbg').setAttribute('stdDeviation','0 0');$('splash').innerHTML='';$('dropg1').style.display='none';
  // ---- 1. the jackpot counter: 10+ rolls to 200+ on five drops
  if(t<T.flood){show('s1',true);counter(t);drops(t);
    const lbl=$('womenlbl');const n=Math.round(clamp((t-DROPS[4]-0.06)/0.3)*12);lbl.textContent='women taught'.slice(0,n);
    const op=t>=T.burst?1-clamp((t-T.burst)/0.1):1;$('ctr').style.opacity=op;lbl.style.opacity=op;
    if(t>=T.burst){const u=clamp((t-T.burst)/(T.flood-T.burst));dot({x:CTR.px,y:CTR.ptop-31,r:lerp(37,2700,ei(u)),c:'#2a9d8f'})}}
  // ---- 2. the flood shrinks down onto the i of Hi
  if(t>=T.flood&&t<T.land){if(t>=T.shrink){show('s2',true);const u=eio((t-T.shrink)/(T.land-T.shrink));
      const hi=$('hi');hi.style.transform='';const r=hi.getBoundingClientRect();const tx=r.left+r.width*0.80,ty=r.top+r.height*0.235;
      dot({x:lerp(CTR.px,tx,u),y:lerp(CTR.ptop,ty,u),r:lerp(2700,37,u)});
      const vb=Math.max(0,24*(1-clamp((t-T.shrink-0.04)/0.16)));$('vbg').setAttribute('stdDeviation',`0 ${vb}`);hi.style.filter='url(#vb)';hi.style.opacity=clamp((t-T.shrink)/0.06)}
    else dot({x:CTR.px,y:CTR.ptop,r:2700})}
  // ---- 3. Hi: land, hop, shrink into the typed lines
  if(t>=T.land&&t<T.toType){show('s2',true);const hi=$('hi');hi.style.opacity=1;hi.style.filter='';hi.style.transform='';const r=hi.getBoundingClientRect();
    const tx=r.left+r.width*0.80,ty=r.top+r.height*0.235;let o={x:tx,y:ty,r:37};
    if(t<T.hop)Object.assign(o,squash(t-T.land,0.45,0.18));
    else if(t<T.hopLand){const D=T.hopLand-T.hop,u=(t-T.hop)/D;o.y=ty-130*Math.sin(Math.PI*u);const v=130*Math.PI/D*Math.cos(Math.PI*u);Object.assign(o,stretch(v));o.by=Math.abs(v)/400}
    else{const u=eio((t-T.hopLand)/(T.toType-T.hopLand));const k=1-(1-84/420)*u;hi.style.transform=`translate(0,${40*u}px) scale(${k})`;
      o={x:r.left+(tx-r.left)*k,y:r.top+40*u+(ty-r.top)*k,r:37*k,...squash(t-T.hopLand,0.4,0.15)}}
    dot(o)}
  // ---- 4. typed intro, one line per hit, the dot is the cursor and the period
  if(t>=T.toType&&t<T.list){show('s3',true);const el=$('typed');
    const L=[["Hi, I'm Hiral",T.l1],["I teach the basics\nof investing",T.l2],["Minus the jargon",T.l3]];let txt='',land=T.l1[2];
    for(let i=0;i<3;i++){const [s,[a,b,c]]=L[i];if(t<a)break;const n=Math.round(clamp((t-a)/(b-a))*s.length);txt+=(i?'\n':'')+s.slice(0,n);land=c}
    setText(el,txt);let a=anchor(el);
    if(t<T.out){dot(cursorOrPeriod(a,t,land,land===T.l3[2]?0.55:0.35));el.style.opacity=1;el.style.transform='';el.style.filter=''}
    else{const u=clamp((t-T.out)/(T.list-T.out));el.style.transform=`translateY(${-60*eio(u)}px)`;el.style.opacity=1-clamp(u*1.6);$('tbg').setAttribute('stdDeviation',`0 ${(14*u).toFixed(1)}`);el.style.filter='url(#tb)';
      const it=$('item');show('s4',true);$('s4').style.opacity=1;$('s4').style.filter='';$('s4').style.transform='';setText(it,'');$('counter').innerHTML='';const b=anchor(it);
      dot({x:lerp(a.x,b.x,eio(u)),y:lerp(a.y,b.y,eio(u))-150*Math.sin(Math.PI*u),r:lerp(a.r,b.r,u),...stretch(150*Math.PI*Math.cos(Math.PI*u)/0.5)})}}
  // ---- 5. what I teach: one item per hit
  if(t>=T.list&&t<T.apex){show('s4',true);const k=Math.min(11,Math.floor((t-T.list)/0.25+1e-6));const u=t-(T.list+k*0.25);const it=$('item');setText(it,ITEMS[k]);
    it.style.opacity=clamp(u/0.05);it.style.transform=`translateY(${(1-eo(u/0.08))*14}px)`;
    $('counter').innerHTML=`${ITEMS[k]} &nbsp;<b style="color:#1a3a5c">${String(k+1).padStart(2,'0')}</b> / 12`;const a=anchor(it);
    if(t<T.jump){const hopY=-26*Math.sin(Math.PI*clamp(u/0.12));dot({x:a.x,y:a.y+hopY,r:a.r+2,...(u>0.12?squash(u-0.12,0.35,0.1):stretch(hopY*40))});$('s4').style.filter='';$('s4').style.opacity=1;$('s4').style.transform=''}
    else{const D=T.apex-T.jump,q=(t-T.jump)/D;const y=lerp(a.y,560,eo(q));dot({x:lerp(a.x,540,eio(q)),y,r:14,...stretch(-(a.y-560)*3*Math.pow(1-q,2)/D),by:Math.min(14,(1-q)*14)});
      $('tbg').setAttribute('stdDeviation',`0 ${(18*clamp(q/0.6)).toFixed(1)}`);$('s4').style.filter='url(#tb)';$('s4').style.opacity=1-clamp(q*1.4);$('s4').style.transform=`translateY(${-40*q}px)`}}
  else{$('s4').style.filter='';$('s4').style.opacity=1;$('s4').style.transform=''}
  // ---- 6. fall, three bounces on the hits, off the ledge into navy
  if(t>=T.apex&&t<T.cards){const floor=1000;let y=floor,o={x:540,r:14};
    if(t<T.land2){const D=T.land2-T.apex,u=(t-T.apex)/D;y=lerp(560,floor,u*u);const v=2*(floor-560)*u/D;Object.assign(o,stretch(v));o.by=Math.min(16,v/350)}
    else if(t<T.ledge){const B=T.bounces;const i=stepAt(B,t);const a0=B[i],a1=B[i+1],amp=[200,90,34][i];const u=(t-a0)/(a1-a0);y=floor-amp*Math.sin(Math.PI*u);
      if(u<0.22)Object.assign(o,squash(t-a0,0.5*amp/200+0.15,0.11));else Object.assign(o,stretch(amp*Math.PI/(a1-a0)*Math.cos(Math.PI*u)))}
    else if(t<T.swell){const D=T.swell-T.ledge,u=(t-T.ledge)/D;y=lerp(floor,1560,u*u);const v=2*(1560-floor)*u/D;Object.assign(o,stretch(v,1/1800));o.by=Math.min(22,v/250)}
    else{const u=clamp((t-T.swell)/(T.cards-T.swell));o.r=lerp(14,2700,ei(u));y=lerp(1560,1400,u);o.c=`rgb(${Math.round(lerp(42,26,u))},${Math.round(lerp(157,58,u))},${Math.round(lerp(143,92,u))})`}
    o.y=y;dot(o)}
  // ---- 7. jargon into plain language: book, three spreads, six games, one per hit
  if(t>=T.cards&&t<T.HEAD){show('s6',true);typed($('plain'),'plain language',t,T.cards,T.plainLand-0.1);const a=anchor($('plain'));dot(cursorOrPeriod(a,t,T.plainLand));
    const k0=stepAt(T.CT,t);const k=k0<0?-1:CMAP[k0];const cw=$('cardwrap'),cap=$('ccap');
    if(k<0){cw.style.opacity=0;cap.textContent=''}
    else{const f=(t-T.CT[k0])*30;if(!CARDS[k])CARDS[k]=cardHTML(k);if(cw.dataset.k!=String(k)){cw.innerHTML=CARDS[k];cw.dataset.k=String(k)}
      cw.style.opacity=clamp(f/2);cw.style.transformOrigin='50% 50%';cw.style.transform=`scale(${0.92+0.08*eob(f/6,1.5)})`;cap.textContent=CAPS[k];cap.style.opacity=k0&&CAPS[k]===CAPS[CMAP[k0-1]]?1:clamp(f/4)}}
  // ---- 8. "Every woman goes from" is typed with the dot leading it, then the dot drops onto each stage
  if(t>=T.HEAD&&t<T.WT[0]){show('s7',true);const ev=$('evh');const H='Every woman\ngoes from';
    const tt=T.ST[0]-0.18;setText(ev,H.slice(0,Math.round(clamp((t-T.HEAD)/(tt-T.HEAD-0.12))*H.length)));const eh=anchor(ev);
    if(t<T.ST[0]){$('dimlist').innerHTML='';setText($('active'),'');
      if(t<tt)dot({x:eh.x+eh.r*2.6,y:eh.y-eh.r*0.2,r:eh.r*1.05,...stretch(0)});else dot({x:eh.x,y:eh.y,r:eh.r,...squash(t-tt,0.45,0.15)})}
    else{const k=stepAt(T.ST,t);const u=t-T.ST[k];
    $('dimlist').innerHTML=STAGES.slice(0,k).map(s=>s+'.').join('<br>');const a=$('active');a.style.top=px(700+k*58+12);const w=STAGES[k];setText(a,w.slice(0,Math.round(clamp(u/0.18)*w.length)));const an=anchor(a);
    if(k===0&&u<0.2){const v=eio(u/0.2);dot({x:lerp(eh.x,an.x,v),y:lerp(eh.y,an.y,v)-90*Math.sin(Math.PI*v),r:lerp(eh.r,an.r,v)})}
    else if(t<T.toWall){a.style.opacity=1;$('dimlist').style.opacity=1;ev.style.opacity=1;dot(cursorOrPeriod(an,u,0.2))}
    else{const v=eio((t-T.toWall)/(T.WT[0]-T.toWall));dot({x:lerp(an.x,540,v),y:lerp(an.y,960,v)-120*Math.sin(Math.PI*v),r:lerp(an.r,100,v)});const o=1-clamp(v*3);a.style.opacity=o;$('dimlist').style.opacity=o;ev.style.opacity=o}}}
  // ---- 9. 200 women fill the frame, doubling on the hits
  if(t>=T.WT[0]&&t<T.mosaic){show('s8',true);const k1=Math.max(0,stepAt(T.WT,t));const f=(t-T.WT[k1])*30;const k=WMAP[k1];const L=wall(k);
    const cc=$('ccard');const cs=lerp(200,170,k/7);cc.style.width=cc.style.height=px(cs);cc.style.borderRadius=px(lerp(100,34,clamp((t-T.WT[0])/0.15)));$('cnum').style.fontSize=px(cs*0.4);$('cnum').style.marginTop=px(cs*0.2);
    $('cnum').textContent=k===7?'200+':String(NS[k]);
    for(let i=0;i<240;i++){const e=tileEls[i];if(t<T.half+0.5&&i<L.cells.length){const c=L.cells[i];e.style.display='block';e.style.left=px(c.x);e.style.top=px(c.y);e.style.width=px(c.w);e.style.height=px(c.h);
        e.style.borderRadius=px(Math.min(18,c.w*0.08));e.style.transformOrigin='50% 50%';e.style.transform=`scale(${f<5?0.78+0.22*eob(f/5,1.3):1})`;e.style.opacity=t>=T.half?1-eo((t-T.half)/0.5):1}else e.style.display='none'}
    cc.style.transform=`translate(-50%,-50%) scale(${1+0.07*Math.exp(-f/3)})`;cc.style.opacity=1;
    {const S=[[22.97,'98%','would highly recommend'],[23.50,'4.7/5','rated by teens']];let k=-1;S.forEach((x,i)=>{if(t>=x[0])k=i});const st=$('stat');
      if(k<0||t>=T.shrinkCard+0.1)st.style.opacity=0;else{const u=t-S[k][0];$('statn').textContent=S[k][1];$('statl').textContent=S[k][2];st.style.opacity=clamp(u/0.06)*(t>=T.shrinkCard?1-clamp((t-T.shrinkCard)/0.1):1);st.style.transform=`scale(${0.9+0.1*eob(u/0.2,1.6)})`}}
    if(t>=T.half){show('half',true);halftone((t-T.half)/(T.mosaic-T.half),clamp((t-T.half)/0.4))}else show('half',false);
    if(t>=T.shrinkCard){const u=eio((t-T.shrinkCard)/(T.mosaic-T.shrinkCard));cc.style.transform=`translate(-50%,-50%) scale(${lerp(1,0.01,u)})`;cc.style.opacity=1-clamp(u*2);dot({x:540,y:960,r:lerp(cs/2,16,u)})}}
  // ---- 10. mosaic: everything, then "You're next."
  if(t>=T.mosaic&&t<T.name){show('s10',true);const q=t-T.mosaic;const m=$('mosaic');m.style.transform=`translate(0,${-q*55}px) rotate(-13deg) scale(${1.1-0.08*eo(q/0.6)-0.04*(q/3)})`;
    $('s10').style.opacity=1;$('mline').textContent='200+ women · 11 games · corporate workshops · one book';$('mline').style.opacity=clamp((t-T.mline)/0.15);
    const [a0,a1,a2]=T.next;typed($('mbig'),"You're next",t,a0,a1);const a=anchor($('mbig'));
    if(t<a0)dot({x:540,y:960,r:16,...squash(q,0.5,0.16)});else if(t<a2){const u=eio((t-a0)/(a2-a0));dot({x:lerp(540,a.x,u),y:lerp(960,a.y,u)-160*Math.sin(Math.PI*u),r:lerp(16,a.r,u)})}
    else{dot({x:a.x,y:a.y,r:a.r,...squash(t-a2,0.45,0.15)});LAST=a}
    if(t>=T.name-0.2)$('s10').style.opacity=1-clamp((t-(T.name-0.2))/0.2)}
  // ---- 11. sign-off
  if(t>=T.name-0.2&&t<T.end){if(t>=T.name)show('s11',true);const q=t-T.name;const pc=$('pcard');pc.style.transform=`translateY(${(1-eo(q/0.4))*120}px)`;pc.style.opacity=clamp(q/0.25);
    typed($('pname'),'Hiral Goel',t,T.name+0.1,T.nameLand-0.1);const a=anchor($('pname'));const am=LAST;
    if(q<0)dot({x:am.x,y:am.y,r:am.r});
    else if(t<T.nameLand){const u=eio(q/(T.nameLand-T.name));dot({x:lerp(am.x,a.x,u),y:lerp(am.y,a.y,u)-140*Math.sin(Math.PI*u),r:lerp(am.r,a.r,u)})}
    else dot({x:a.x,y:a.y,r:a.r,...squash(t-T.nameLand,0.4,0.15)});
    $('prole').style.opacity=clamp((t-T.role)/0.15);$('purl').style.opacity=clamp((t-T.url)/0.15)}
  // ---- 12. the dot floods, cream opens out of it, the logo lands
  if(t>=T.end){show('s11',true);const a=anchor($('pname'))||{x:540,y:1500,r:10};
    if(t<T.logo){const u=eio((t-T.end)/(T.logo-T.end));dot({x:lerp(a.x,540,u),y:lerp(a.y,960,u),r:lerp(a.r,2700,ei(u))})}
    else{dot({x:540,y:960,r:2700});show('s12',true);const u=clamp((t-T.logo)/0.3);const R=lerp(0,2300,ei(u));$('s12').style.zIndex=61;$('s12').style.clipPath=`circle(${R}px at 540px 960px)`;
      const lu=clamp((t-T.logo-0.12)/0.42);$('logo').style.transform=`scale(${0.6+0.4*eob(lu,1.8)})`;$('logo').style.opacity=clamp(lu*2.5);$('lurl').style.opacity=clamp((t-T.logo-0.63)/0.2)}}
  else{$('s12').style.clipPath='';$('s12').style.zIndex=''}
  drawDot();window.SEEKED=t;
}
document.fonts.load('700 330px Lora').then(()=>document.fonts.load('800 26px Nunito')).then(()=>document.fonts.load('700 italic 74px Lora')).then(()=>{buildCounter();buildTiles();buildMosaic();for(let k=0;k<10;k++)CARDS[k]=cardHTML(k);
  const imgs=[...document.images];Promise.all(imgs.map(i=>i.complete?1:new Promise(r=>{i.onload=i.onerror=r}))).then(()=>{window.READY=true});});
window.seek=seek;
