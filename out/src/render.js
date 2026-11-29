const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [,,out,mode]=process.argv;fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('http://127.0.0.1:8765/reel.html');await p.evaluate(()=>loadAll());
const el=await p.$('#stage');
const times=mode==='preview'?[2,3.5,6,8,10.3,12.5,16,19.5,24.5,28,31]:[...Array(Math.round(+process.argv[4]*30)).keys()].map(i=>i/30);
for(let i=0;i<times.length;i++){await p.evaluate(t=>render(t),times[i]);
 await el.screenshot({path:`${out}/f${String(i).padStart(4,'0')}.${mode==='preview'?'png':'jpg'}`,...(mode==='preview'?{}:{type:'jpeg',quality:95})});}
await b.close();})();
