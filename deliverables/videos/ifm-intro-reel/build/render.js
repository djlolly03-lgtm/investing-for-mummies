// node render.js stills 0.5,1.2,...   -> stills/s<t>.jpg
// node render.js all [fps] [t0 t1]    -> frames/f%05d.jpg
const puppeteer=require('puppeteer-core'),path=require('path'),fs=require('fs');
const mode=process.argv[2]||'stills';
(async()=>{
  const b=await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',
    args:['--no-sandbox','--force-device-scale-factor=1','--allow-file-access-from-files','--hide-scrollbars']});
  const p=await b.newPage();await p.setViewport({width:1080,height:1920,deviceScaleFactor:1});
  p.on('pageerror',e=>console.log('PAGEERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('CONSOLE',m.text())});
  await p.goto('file://'+path.join(__dirname,process.env.PAGE||'index.html'));await p.waitForFunction('window.READY===true',{timeout:60000});await new Promise(r=>setTimeout(r,300));
  if(mode==='stills'){fs.mkdirSync('stills',{recursive:true});for(const t of process.argv[3].split(',').map(Number)){await p.evaluate(`seek(${t})`);await p.screenshot({path:`stills/s${t.toFixed(2)}.jpg`,type:'jpeg',quality:90})}}
  else{const fps=+(process.argv[3]||30),t0=+(process.argv[4]||0),t1=+(process.argv[5]||31.23);fs.mkdirSync('frames',{recursive:true});const T=Date.now();
    for(let f=Math.round(t0*fps);f<Math.round(t1*fps);f++){await p.evaluate(`seek(${f/fps})`);await p.screenshot({path:`frames/f${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:92})}
    console.log('frames done',((Date.now()-T)/1000).toFixed(0)+'s')}
  await b.close();})();
