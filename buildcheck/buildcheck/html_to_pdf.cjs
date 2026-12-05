// Usage: node html_to_pdf.cjs <input.html> <output.pdf>
const { chromium } = require('playwright');
(async () => {
  const [input, output] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + input, { waitUntil: 'load' });
  await page.pdf({ path: output, format: 'Letter', margin: { top: '0.6in', bottom: '0.6in', left: '0.6in', right: '0.6in' }, printBackground: true });
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
