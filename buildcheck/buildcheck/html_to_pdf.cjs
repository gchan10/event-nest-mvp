// Usage: node html_to_pdf.cjs <input.html> <output.pdf>
const { chromium } = require('playwright');
(async () => {
  const [input, output] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + input, { waitUntil: 'load' });
  const footer = '<div style="font:7.5px Helvetica,Arial,sans-serif;color:#6b7280;width:100%;padding:0 0.55in;' +
    'display:flex;justify-content:space-between"><span>BuildCheck ADU Property Assessment · public-record research, ' +
    'not a determination</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>';
  await page.pdf({ path: output, format: 'Letter', preferCSSPageSize: true, printBackground: true,
                   displayHeaderFooter: true, headerTemplate: '<span></span>', footerTemplate: footer });
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
