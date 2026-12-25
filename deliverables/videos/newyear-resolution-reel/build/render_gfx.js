// usage: node render_gfx.js front|back f0 f1  -> ov/ | bk/ (alpha PNG, empty frames skipped)   |   node render_gfx.js stills f,f,f -> stills/
const puppeteer=require('puppeteer-core'),path=require('path'),fs=require('fs');
const mode=process.argv[2];
(async()=>{
  const b=await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',
    args:['--no-sandbox','--force-device-scale-factor=1','--allow-file-access-from-files','--hide-scrollbars']});
  const p=await b.newPage(); await p.setViewport({width:1080,height:1920,deviceScaleFactor:1});
  p.on('pageerror',e=>console.log('PAGEERR',e.message));
  await p.goto('file://'+path.join(__dirname,'gfx.html')); await p.waitForFunction('window.READY===true'); await new Promise(r=>setTimeout(r,400));
  const pad=f=>String(f).padStart(5,'0');
  const shot=async(f,layer,dir,pre='f')=>{ const n=await p.evaluate(`SEEK(${f},'${layer}')`); if(n) await p.screenshot({path:path.join(__dirname,dir,`${pre}${pad(f)}.png`),omitBackground:true}); };
  if(mode==='stills'){ fs.mkdirSync(path.join(__dirname,'stills'),{recursive:true});
    for(const f of process.argv[3].split(',').map(Number)){ await shot(f,'back','stills','b'); await shot(f,'front','stills','o'); }
  } else { const dir=mode==='back'?'bk':'ov'; fs.mkdirSync(path.join(__dirname,dir),{recursive:true}); const t0=Date.now();
    for(let f=+process.argv[3];f<+process.argv[4];f++) await shot(f,mode,dir);
    console.log(mode,process.argv[3],process.argv[4],((Date.now()-t0)/1000).toFixed(0)+'s'); }
  await b.close();
})();
