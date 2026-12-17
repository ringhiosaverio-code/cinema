// usage: node cap.cjs <sceneId> <fps> [maxFrames]
const { chromium } = require('playwright');const fs=require('fs');
const id=process.argv[2],fps=+process.argv[3],maxF=+(process.argv[4]||1e9);
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1280,height:1000}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:5199/#/scene/'+id);await p.waitForTimeout(2500);
const dir=`vid/${id}`;fs.mkdirSync(dir,{recursive:true});
// audio mixdown -> raw f32 stereo
const mix=await p.evaluate(async()=>{const pl=window.__player;const b=await pl.mixdown(44100);const f=a=>{const u=new Uint8Array(a.buffer);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)};return {l:f(b.getChannelData(0)),r:f(b.getChannelData(1)),dur:pl.def.duration}});
fs.writeFileSync(`${dir}/l.f32`,Buffer.from(mix.l,'base64'));fs.writeFileSync(`${dir}/r.f32`,Buffer.from(mix.r,'base64'));
const el=await p.$('.stage');const n=Math.min(maxF,Math.ceil(mix.dur*fps));const t0=Date.now();
for(let i=0;i<n;i++){await p.evaluate(t=>{const pl=window.__player;pl.t=t;pl.renderAt(t);},i/fps);await el.screenshot({path:`${dir}/f${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:90});}
console.log(id,'frames',n,'sec',((Date.now()-t0)/1000).toFixed(0),errs.join('|')||'ok');await b.close();})();
