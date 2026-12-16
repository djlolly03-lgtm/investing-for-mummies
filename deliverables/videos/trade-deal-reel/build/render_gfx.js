// usage: node render_gfx.js over [f0 f1] | under | mask | stills f,f,f   -> ov/ (alpha PNG) | un/ | mk/ | stills/
const puppeteer=require('puppeteer-core'),path=require('path'),fs=require('fs');
const TL=JSON.parse(fs.readFileSync(path.join(__dirname,'tl.json'),'utf8'));
const mode=process.argv[2];
(async()=>{
  const b=await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',
    args:['--no-sandbox','--force-device-scale-factor=1','--allow-file-access-from-files','--hide-scrollbars']});
  const p=await b.newPage(); await p.setViewport({width:1080,height:1920,deviceScaleFactor:1});
  p.on('pageerror',e=>console.log('PAGEERR',e.message));
  await p.goto('file://'+path.join(__dirname,'gfx.html')); await p.waitForFunction('window.READY===true'); await new Promise(r=>setTimeout(r,500));
  const pad=f=>String(f).padStart(5,'0');
  const shot=id=>TL.shots.find(s=>s.id===id);
  if(mode==='stills'){ const out=path.join(__dirname,'stills'); fs.mkdirSync(out,{recursive:true});
    for(const f of process.argv[3].split(',').map(Number)){ await p.evaluate(`SEEK(${f},'over')`); await p.screenshot({path:path.join(out,`o${pad(f)}.png`),omitBackground:true}); }
  } else if(mode==='under'||mode==='mask'){ const id=mode==='under'?'thennow':'knock'; const out=path.join(__dirname,mode==='under'?'un':'mk'); fs.rmSync(out,{recursive:true,force:true}); fs.mkdirSync(out);
    const h=shot(id); for(let f=h.f0;f<h.f1;f++){ await p.evaluate(`SEEK(${f},'${mode}')`); await p.screenshot({path:path.join(out,`f${pad(f)}.png`),omitBackground:mode==='under'}); }
  } else { const out=path.join(__dirname,'ov'); const f0=+(process.argv[3]||0), f1=+(process.argv[4]||TL.total); fs.mkdirSync(out,{recursive:true}); const t0=Date.now();
    for(let f=f0;f<f1;f++){ await p.evaluate(`SEEK(${f},'over')`); await p.screenshot({path:path.join(out,`f${pad(f)}.png`),omitBackground:true}); }
    console.log('over',f0,f1,((Date.now()-t0)/1000).toFixed(0)+'s'); }
  await b.close();
})();
