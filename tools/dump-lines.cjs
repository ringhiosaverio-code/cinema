const { chromium } = require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ids=['ep01-panoramica','ep01-vetrata','ep01-parata','ep01-casa','ep01-arena','ep01-cambiati','ep01-dispersi','pilot','ep01-consiglio','ep01-stanza'];const out={};
for(const id of ids){const p=await b.newPage();await p.goto('http://localhost:5199/#/scene/'+id);await p.waitForTimeout(2500);
out[id]=await p.evaluate(()=>window.__player.lines.map(l=>({char:l.char,t0:l.t0,text:l.text,rate:l.rate,pitch:l.pitch,kind:l.kind,f0:l.f0,mood:l.mood,dur:l.ls.duration})));await p.close();}
fs.writeFileSync(process.argv[2]||'lines.json',JSON.stringify(out,null,1));console.log(Object.values(out).reduce((a,b)=>a+b.length,0),'lines');await b.close();})();
