const {chromium}=require('playwright');const fs=require('fs');(async()=>{const E=process.argv[2],a=process.argv.slice(3);const b=await chromium.launch();
const mk=async()=>{const pg=await b.newPage({viewport:{width:1920,height:1080}});await pg.goto('file://'+__dirname+'/'+E+'.html');await pg.evaluate(async()=>{draw(0);await document.fonts.load('800 50px B','هرم 4');await document.fonts.load('600 50px B','هرم 4');await document.fonts.ready});return pg};
if(a[0]=='s'){const pg=await mk();for(const t of a.slice(1)){await pg.evaluate(t=>draw(+t),t);await pg.screenshot({path:__dirname+`/shot${E}_${t.padStart(6,'0')}.png`})}}
else{fs.mkdirSync(__dirname+'/f'+E,{recursive:true});const N=Math.floor((await (await mk()).evaluate(()=>END))*30);let n=0;await Promise.all([0,1,2,3].map(async()=>{const pg=await mk();while(n<N){const i=n++;await pg.evaluate(t=>draw(t),i/30);await pg.screenshot({path:__dirname+`/f${E}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:95})}}))}
await b.close()})()
