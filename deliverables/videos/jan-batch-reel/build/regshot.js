// node regshot.js  -> gfx/reg_full.png (mobile, 3x) + gfx/reg_map.json (where the key elements sit)
const puppeteer=require('puppeteer-core'),fs=require('fs'),path=require('path');
const W=+(process.argv[2]||390),SUF=process.argv[2]?'_'+process.argv[2]:'';
(async()=>{
  const b=await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--no-sandbox','--hide-scrollbars']});
  const p=await b.newPage();await p.setViewport({width:W,height:700,deviceScaleFactor:3,isMobile:true,hasTouch:true});
  await p.setUserAgent('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1');
  await p.goto('https://register.investingformummies.com',{waitUntil:'networkidle2',timeout:60000});
  await new Promise(r=>setTimeout(r,2500));
  const info=await p.evaluate(()=>{const H=document.documentElement.scrollHeight;const els=[...document.querySelectorAll('a,button,h1,h2,h3,span,div,p')].map(e=>{const r=e.getBoundingClientRect();return{tag:e.tagName,text:(e.innerText||'').trim().slice(0,70),x:Math.round(r.x),y:Math.round(r.y+scrollY),w:Math.round(r.width),h:Math.round(r.height)}}).filter(e=>e.text&&e.w>0&&e.y<1300&&e.text.length<60);return{H,title:document.title,els}});
  fs.writeFileSync(path.join(__dirname,'gfx/reg_map'+SUF+'.json'),JSON.stringify(info,null,1));
  await p.screenshot({path:path.join(__dirname,'gfx/reg_full'+SUF+'.png'),fullPage:true});
  console.log(info.title,'height',info.H,'elements',info.els.length);await b.close()})();
