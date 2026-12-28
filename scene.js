const INK='#1F2347',CR='#FFF4E0',CO='#FF6B57',YE='#FFC83D',TE='#14A697',BL='#3D7BFF';
const c=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),p=(t,s,d)=>c((t-s)/d),L=(a,b,k)=>a+(b-a)*k;
const io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,out=x=>1-Math.pow(1-x,3),bk=x=>x<=0?0:x>=1?1:1+2.7*Math.pow(x-1,3)+1.7*Math.pow(x-1,2);
const g=(x,y,s,r,b)=>`<g transform="translate(${x} ${y}) rotate(${r}) scale(${Math.max(s,0.0001)})">${b}</g>`;
const T=(x,y,sz,f,s,w=800)=>`<text x="${x}" y="${y}" font-size="${sz}" font-weight="${w}" fill="${f}">${s}</text>`;
const tx=(t,s,y,sz,f,str,w)=>{const k=p(t,s,.45);return `<g opacity="${c(k*2)}">${g(540,y+(1-out(k))*70,1,0,T(0,0,sz,f,str,w))}</g>`};
const bg=f=>`<rect width="1080" height="1920" fill="${f}"/>`;
const num=(t,n,f,tc)=>g(540,270,bk(p(t,.15,.5)),0,`<circle r="78" fill="${f}"/>`+T(0,34,100,tc,n));
const head=(t,n,a,b,f,bf,bt)=>num(t,n,bf,bt)+tx(t,.3,480,118,f,a)+tx(t,.55,590,56,f,b,600);
const phone=()=>`<rect x="-150" y="-280" width="300" height="560" rx="44" fill="${INK}"/><rect x="-126" y="-236" width="252" height="472" rx="16" fill="${BL}"/><circle r="62" fill="${CR}"/><path d="M-20-32L36 0L-20 32Z" fill="${BL}"/>`;
const cup=f=>`<path d="M-62-95H62L84 95H-84Z" fill="${f}"/><rect x="-92" y="78" width="184" height="26" rx="13" fill="${CR}"/>`;
const sock=(f,f2)=>`<path d="M-42-100H42V10C42 24 60 34 84 44C112 56 108 100 70 100H-6C-34 100-42 80-42 56Z" fill="${f}"/><rect x="-50" y="-108" width="100" height="40" rx="12" fill="${f2}"/><path d="M-42-36H42V-12H-42Z" fill="${f2}"/>`;
const car=()=>`<rect x="-66" y="-46" width="30" height="92" rx="8" fill="${INK}"/><rect x="28" y="-46" width="30" height="92" rx="8" fill="${INK}"/><rect x="-86" y="-38" width="172" height="76" rx="26" fill="${CO}"/><rect x="-44" y="-28" width="82" height="56" rx="14" fill="${CR}"/><rect x="-22" y="-28" width="36" height="56" fill="${CO}"/>`;
const bear=()=>`<circle cx="-62" cy="-78" r="34" fill="#B8733C"/><circle cx="62" cy="-78" r="34" fill="#B8733C"/><ellipse cy="100" rx="86" ry="92" fill="#B8733C"/><circle r="100" cy="-10" fill="#CC8648"/><ellipse cy="22" rx="46" ry="36" fill="${CR}"/><circle cx="-36" cy="-26" r="11" fill="${INK}"/><circle cx="36" cy="-26" r="11" fill="${INK}"/><ellipse cy="8" rx="15" ry="10" fill="${INK}"/><path d="M-16 26Q0 42 16 26" stroke="${INK}" stroke-width="6" fill="none" stroke-linecap="round"/>`;
const S=[];
// hook
S.push(t=>{const k=io(p(t,2.1,.7));let o=bg(YE);
 const sh=t<2.1?Math.sin(t*16)*3*p(t,.6,.2):0;
 o+=g(L(540,-400,k),1130,bk(p(t,0.0,.5))*.0+1,sh-k*50,phone());
 const it=[()=>g(0,0,1.25,0,cup(CO)),()=>g(0,0,1.25,0,sock(BL,CR)),()=>g(0,0,1.35,0,car()),()=>g(0,0,1.1,0,bear())],xy=[[330,980],[750,980],[330,1310],[750,1290]];
 it.forEach((f,i)=>o+=g(...xy[i],bk(p(t,2.5+i*.16,.45)),Math.sin(t*3+i)*4,f()));
 o+=tx(t+.4,0,420,138,INK,'أبعد عنه الجوال')+tx(t,.5,560,78,INK,'4 ألعاب من أغراض بيتك',600);return o});
// cups
S.push(t=>{let o=bg(TE)+`<rect y="1370" width="1080" height="550" fill="#0E8579"/>`+head(t,'1','هرم الكاسات','6 كاسات بلاستيك وشرّاب ملفوف',CR,YE,INK);
 const P=[[340,1266],[540,1266],[740,1266],[440,1062],[640,1062],[540,858]],H=4.35;
 P.forEach(([x,y],i)=>{const k=p(t,.9+i*.36,.38);if(k<=0)return;let X=x,Y=L(y-900,y,k*k),r=0;const q=p(t,.9+i*.36+.38,.25);
  let sy=1-Math.sin(q*Math.PI)*.12;
  const h=t-H-(x-340)/2600;if(h>0){const v=[260,420,640,330,560,480][i],u=[-350,-480,-430,-620,-580,-600][i];X=x+v*h;Y=Math.min(1290+i*6,y+u*h+1500*h*h);r=[70,160,-120,220,-200,300][i]*Math.min(h,1)}
  o+=`<g transform="translate(${X} ${Y}) rotate(${r}) translate(0 95) scale(1 ${sy}) translate(0 -95)">${cup(i%2?YE:CO)}</g>`});
 const b=p(t,3.75,.6);if(b>0){const a=t-H;const X=a<0?L(-120,300,b):300+a*170,Y=a<0?1100-Math.sin(b*Math.PI)*170:Math.min(1300,1100+900*a*a);
  o+=g(X,Y,1,t*400,`<circle r="68" fill="${BL}"/><path d="M-60-30Q0 10 60-30M-60 30Q0-10 60 30" stroke="${CR}" stroke-width="13" fill="none"/>`)}
 return o+tx(t,2.9,1540,70,CR,'يبنيه، وبعدها يطيّحه')});
// socks
S.push(t=>{let o=bg(CR)+head(t,'2','جوّز الشراريب','اخلط الشراريب وخله يلقى كل زوج',INK,CO,CR);
 const C=[[CO,YE],[BL,CR=='x'?0:'#BBD0FF'],[TE,YE]],O=[0,1,2,2,0,1],seen={};
 o+=`<rect x="60" y="1410" width="970" height="18" rx="9" fill="${INK}"/>`;
 [220,540,860].forEach((x,k)=>{const q=bk(p(t,2.45+k*.95,.35));o+=g(x-10,1500,q,0,`<circle r="42" fill="${TE}"/><path d="M-18 2L-5 16L20-13" stroke="#fff" stroke-width="11" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`)});
 O.map((k,i)=>({k,i})).sort((a,b)=>a.k==b.k?0:b.k-a.k).forEach(({k,i})=>{const n=seen[k]=(seen[k]||0)+1;const m=io(p(t,1.8+k*.95,.6));
  const X=L([230,530,830][i%3],[210,530,850][k]+(n==1?-68:58),m),Y=L(i<3?780:1040,1300,m)-Math.sin(m*Math.PI)*60;
  o+=g(X,Y,bk(p(t,.75+i*.09,.4)),L([-14,10,-6,12,-10,16][i],0,m)+Math.sin(t*3+i)*3*(1-m),sock(...C[k]))});
 return o+tx(t,4.6,1660,66,INK,'ورتّب لك الغسيل بعد')});
// road
S.push(t=>{const R=document.getElementById('road'),len=R.getTotalLength(),d=R.getAttribute('d');let o=bg(BL)+head(t,'3','طريق السيارات','شريط لاصق على الأرض وسيارة',CR,YE,INK);
 const k=io(p(t,.8,1.5)),m=io(p(t,2.3,2.7))*len;
 o+=`<path d="${d}" fill="none" stroke="${INK}" stroke-width="136" stroke-linecap="round" stroke-dasharray="${len}" stroke-dashoffset="${len*(1-k)}" opacity="${k>0?1:0}"/>`;
 const kk=p(t,1.7,.4);o+=`<path d="${d}" fill="none" stroke="${CR}" stroke-width="9" stroke-dasharray="36 30" opacity="${kk}"/>`;
 o+=g(200,1400,bk(p(t,1.0,.4)),0,`<rect x="-85" y="-10" width="170" height="100" rx="10" fill="${CR}"/><path d="M-110 0L0-90L110 0Z" fill="${CO}"/><rect x="-22" y="30" width="44" height="60" rx="6" fill="${INK}"/>`);
 o+=g(860,1420,bk(p(t,2.0,.4)),0,`<rect x="-105" y="-40" width="210" height="120" rx="12" fill="${YE}"/>`+T(0,44,70,INK,'بقالة'));
 const a=R.getPointAtLength(Math.max(0,m-4)),b=R.getPointAtLength(Math.min(len,m+4)),q=R.getPointAtLength(m);
 o+=g(q.x,q.y,bk(p(t,1.9,.4))*1.02,Math.atan2(b.y-a.y,b.x-a.x)*180/Math.PI,car());
 return o+tx(t,3.4,1630,66,CR,'اختر شريط ما يخرّب الأرضية')});
// torch
S.push(t=>{const N='#12152E';let o=bg(N);const K=[[0,250,900],[1.0,300,980],[1.9,800,880],[2.8,330,1300],[3.6,770,1270],[9,770,1270]];let x=0,y=0;for(let i=0;i<5;i++)if(t>=K[i][0]&&t<=K[i+1][0]){const k=io(p(t,K[i][0],K[i+1][0]-K[i][0]));x=L(K[i][1],K[i+1][1],k);y=L(K[i][2],K[i+1][2],k)}
 const r=bk(p(t,.5,.4))*210+io(p(t,4.1,.6))*50;
 const room=`<rect y="660" width="1080" height="900" fill="#FFE2A0"/><rect y="1400" width="1080" height="160" fill="#D99A5B"/><g><rect x="130" y="840" width="300" height="230" rx="12" fill="${CR}" stroke="${INK}" stroke-width="12"/><path d="M150 1050L240 930L310 1010L350 960L412 1050Z" fill="${TE}"/><circle cx="350" cy="905" r="24" fill="${CO}"/></g><g><rect x="792" y="880" width="16" height="190" fill="${INK}"/><path d="M730 900L765 760H835L870 900Z" fill="${CO}"/><rect x="690" y="1060" width="220" height="24" rx="8" fill="${INK}"/></g><g><rect x="110" y="1210" width="420" height="180" rx="40" fill="${BL}"/><rect x="80" y="1270" width="90" height="150" rx="30" fill="#2C5FD0"/><rect x="470" y="1270" width="90" height="150" rx="30" fill="#2C5FD0"/></g>`;
 o+=`<clipPath id="tor"><circle cx="${x}" cy="${y}" r="${Math.max(0,r)}"/></clipPath><g clip-path="url(#tor)">${room}${g(770,1260+(-Math.abs(Math.sin(p(t,4.1,1.2)*Math.PI*2))*40),1,0,bear())}</g>`;
 o+=`<circle cx="${x}" cy="${y}" r="${Math.max(0,r)}" fill="none" stroke="${YE}" stroke-width="10"/>`;
 const s=p(t,4.1,.7);if(s>0&&s<1)for(let i=0;i<12;i++){const a=i*Math.PI/6,d=L(250,350,out(s));o+=`<circle cx="${770+Math.cos(a)*d}" cy="${1270+Math.sin(a)*d}" r="${16*(1-s)}" fill="${i%2?YE:CO}"/>`}
 return o+head(t,'4','كنز الظلام','طفّ النور وعطه كشاف',CR,YE,INK)+tx(t,4.2,1660,70,CR,'خبّ له دبدوب يدوّر عليه')});
// end
S.push(t=>{let o=bg(CO);const it=[()=>g(0,0,1.1,0,cup(YE)),()=>g(0,0,1.1,0,sock(BL,CR)),()=>g(0,0,1.15,0,car().replaceAll(CO,TE)),()=>g(0,0,.95,0,bear())];
 it.forEach((f,i)=>o+=g([300,760,300,760][i],[1020,1020,1330,1310][i],bk(p(t,.35+i*.12,.45)),Math.sin(t*3+i)*5,f()));
 return o+tx(t,.2,430,140,CR,'جرّب وحدة اليوم')+tx(t,.6,570,72,CR,'واحفظ المقطع للويكند',600)+tx(t,1.3,1630,62,CR,'اكتب لي: كم عمر طفلك؟')});
const ST=[0,4.2,10.4,16.8,23.2,29.6],END=34;window.END=END;
window.draw=t=>{let i=0;while(i<5&&t>=ST[i+1])i++;const l=t-ST[i];let o='';
 if(i&&l<.5){o=S[i-1](ST[i]-ST[i-1]+l)+`<clipPath id="w"><circle cx="540" cy="960" r="${io(l/.5)*1120}"/></clipPath><g clip-path="url(#w)">${S[i](l)}</g>`}else o=S[i](l);
 document.getElementById('s').innerHTML=o};
