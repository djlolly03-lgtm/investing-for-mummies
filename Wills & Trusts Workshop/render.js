const puppeteer = require('/opt/homebrew/lib/node_modules/puppeteer');
(async () => {
  const dir = process.argv[2];
  const b = await puppeteer.launch({headless: 'new'});
  const p = await b.newPage();
  await p.goto('file://' + dir + '/notes.html', {waitUntil: 'networkidle0', timeout: 60000});
  await p.evaluateHandle('document.fonts.ready');
  await p.pdf({path: dir + '/notes.pdf', format: 'A4', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: false, headerTemplate: '<span></span>',
    footerTemplate: '<div style="width:100%;font-family:Nunito,sans-serif;font-size:7.5pt;color:#8aa0a8;padding:0 14mm;display:flex;justify-content:space-between"><span>Investing for Mummies · Wills &amp; Trusts deck review</span><span class="pageNumber"></span></div>'});
  await b.close();
})();
