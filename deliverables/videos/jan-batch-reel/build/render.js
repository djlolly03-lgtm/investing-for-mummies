// node render.js stills 0.5,1.2,...        -> stills/s<t>.jpg
// node render.js video out.mp4 [t0 t1]     -> frames piped straight into ffmpeg (no frame files on disk)
// NODE_PATH=~/.claude/skills/gstack/node_modules
const puppeteer=require('puppeteer-core'),path=require('path'),fs=require('fs'),{spawn}=require('child_process');
const TL=JSON.parse(fs.readFileSync(path.join(__dirname,'tl.json')));
const mode=process.argv[2]||'stills';
(async()=>{
  const b=await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',
    args:['--no-sandbox','--force-device-scale-factor=1','--allow-file-access-from-files','--hide-scrollbars','--font-render-hinting=none']});
  const p=await b.newPage();await p.setViewport({width:1080,height:1920,deviceScaleFactor:1});
  p.on('pageerror',e=>console.log('PAGEERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('CONSOLE',m.text())});
  await p.goto('file://'+path.join(__dirname,'index.html')+(process.env.Q?'?'+process.env.Q:''));await p.waitForFunction('window.READY===true',{timeout:60000});await new Promise(r=>setTimeout(r,300));
  if(mode==='stills'){fs.mkdirSync(path.join(__dirname,'stills'),{recursive:true});
    for(const t of process.argv[3].split(',').map(Number)){await p.evaluate(t=>seek(t),t);await p.screenshot(process.env.PNG?{path:path.join(__dirname,`stills/s${t.toFixed(2).padStart(5,'0')}.png`),type:'png'}:{path:path.join(__dirname,`stills/s${t.toFixed(2).padStart(5,'0')}.jpg`),type:'jpeg',quality:90})}}
  else{const out=process.argv[3],fps=TL.fps,t0=+(process.argv[4]||0),t1=+(process.argv[5]||TL.T.total);
    const ff=spawn('/opt/homebrew/bin/ffmpeg',['-nostdin','-v','error','-y','-f','image2pipe','-framerate',String(fps),'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-r',String(fps),out],{stdio:['pipe','inherit','inherit']});
    const T0=Date.now();let n=0;
    for(let f=Math.round(t0*fps);f<Math.round(t1*fps);f++){await p.evaluate(t=>seek(t),f/fps);const buf=await p.screenshot({type:'jpeg',quality:96});
      if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));n++}
    ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log(n,'frames ->',out,((Date.now()-T0)/1000).toFixed(0)+'s')}
  await b.close();})();
