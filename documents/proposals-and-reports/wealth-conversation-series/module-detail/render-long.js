// Renders a one-page, continuous-scroll document (no page breaks) to PDF: the page is as tall as the content.
//   node render-long.js one-pager-phone.html "The Wealth Conversation by Hiral Goel.pdf"
// The PDF lands in documents/proposals-and-reports/ (outside CLAUDE/, so it is never deployed).
const path = require('path');
const puppeteer = require('/opt/homebrew/lib/node_modules/puppeteer');

const [src, out] = process.argv.slice(2);
const OUT = path.join(__dirname, '..', '..', out);

(async () => {
  // 'shell' headless: the new headless mode hangs on capture in this sandbox
  const browser = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox', '--disable-gpu', '--allow-file-access-from-files'] });
  const page = await browser.newPage();
  await page.setViewport({ width: 510, height: 900 });  // 135 mm at 96 dpi
  await page.goto('file://' + path.join(__dirname, src), { waitUntil: 'load' });
  await page.evaluateHandle('document.fonts.ready');
  const h = await page.evaluate(() => Math.ceil(document.documentElement.scrollHeight));
  const wide = await page.evaluate(() => [...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > 512).length);
  await page.pdf({ path: OUT, width: '135mm', height: (h + 2) + 'px', printBackground: true, pageRanges: '1' });
  await browser.close();
  console.log(JSON.stringify({ heightPx: h, elementsWiderThanPage: wide }));
  console.log('wrote', OUT);
})();
