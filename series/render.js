const {chromium}=require('playwright');const fs=require('fs');(async()=>{const D=__dirname+'/../ep'+process.argv[2],a=process.argv.slice(3);const b=await chromium.launch();
const mk=async()=>{const pg=await b.newPage({viewport:{width:1080,height:1920}});await pg.goto('file://'+D+'/index.html');await pg.evaluate(async()=>{draw(0);await document.fonts.load('800 50px B','هرم 4');await document.fonts.load('600 50px B','هرم 4');await document.fonts.ready});return pg};
if(a[0]=='s'){const pg=await mk();for(const t of a.slice(1)){await pg.evaluate(t=>draw(+t),t);await pg.screenshot({path:D+`/s_${t.padStart(6,'0')}.png`})}}
else{fs.mkdirSync(D+'/f',{recursive:true});const N=Math.round(134*30);let n=0;await Promise.all([0,1,2,3].map(async()=>{const pg=await mk();while(n<N){const i=n++;await pg.evaluate(t=>draw(t),i/30);await pg.screenshot({path:D+`/f/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:95})}}))}
await b.close()})()
