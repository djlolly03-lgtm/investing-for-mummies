// node render_ov.js f0 f1  |  node render_ov.js stills f,f,f     -> ov/fNNNNN.png (alpha)
const puppeteer=require('puppeteer-core'),path=require('path'),fs=require('fs');
(async()=>{
  const b=await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--no-sandbox','--force-device-scale-factor=1','--allow-file-access-from-files','--hide-scrollbars']});
  const p=await b.newPage(); await p.setViewport({width:1080,height:1920,deviceScaleFactor:1}); p.on('pageerror',e=>console.log('PAGEERR',e.message));
  await p.goto('file://'+path.join(__dirname,'santa.html')); await p.waitForFunction('window.READY===true'); await new Promise(r=>setTimeout(r,400));
  const out=path.join(__dirname,'ov'); fs.mkdirSync(out,{recursive:true});
  // load the pictures once so no frame is shot before they decode
  await p.evaluate(async()=>{for(const s of ['ph/IFM-376.jpg','ph/IFM-834.jpg','ph/IFM-576.jpg','logo.png','alarm.png']){const i=new Image();i.src=s;await i.decode();(window.K=window.K||[]).push(i)}});
  const L=process.argv[2]==='stills'?process.argv[3].split(',').map(Number):Array.from({length:process.argv[3]-process.argv[2]},(_,i)=>+process.argv[2]+i);
  for(const f of L){ await p.evaluate(`SEEK(${f})`); await p.screenshot({path:path.join(out,`f${String(f).padStart(5,'0')}.png`),omitBackground:true}); }
  console.log('overlays',L.length); await b.close();
})();
