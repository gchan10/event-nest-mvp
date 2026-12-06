// Capture storefront prototype screens (desktop + mobile) and visible copy.
// Usage: node qa_storefront_capture.cjs <gate_base_url> <testmode_base_url> <out_dir>
const { chromium, devices } = require('playwright');
const fs = require('fs');
const path = require('path');

const [GATE, TEST, OUT] = process.argv.slice(2);
const copy = {};

async function fill(p, o) {
  await p.fill('input[name=address]', o.address);
  await p.selectOption('select[name=municipality]', o.municipality);
  await p.selectOption('select[name=project_type]', o.project_type);
  await p.fill('input[name=proposed_sqft]', o.proposed || '');
  await p.fill('input[name=principal_gfa_sqft]', o.gfa || '');
  if (o.prov !== undefined) await p.selectOption('select[name=gfa_provenance]', o.prov);
}

async function run(layout, ctxOpts) {
  const b = await chromium.launch();
  const ctx = await b.newContext(ctxOpts);
  const p = await ctx.newPage();
  const shot = async (name, full = true) => {
    await p.screenshot({ path: path.join(OUT, `${layout}_${name}.png`), fullPage: full });
    if (layout === 'desktop') copy[name] = { url: p.url().replace(/\/order\/[^/]+/, '/order/<id>'), text: await p.innerText('body') };
  };
  const newton = { address: '22 Lake Ave', municipality: 'Newton', project_type: 'internal', proposed: '600', gfa: '', prov: '' };

  await p.goto(GATE + '/'); await shot('01_landing_pricing_markets_samples');
  await fill(p, newton); await p.locator('form').scrollIntoViewIfNeeded(); await shot('02_intake_filled');
  await p.click('button[type=submit]'); await shot('03_release_gate_blocked_newton');
  await p.goto(GATE + '/'); await fill(p, { ...newton, address: '90 Gore St', municipality: 'Cambridge', project_type: 'attached', proposed: '900' });
  await p.click('button[type=submit]'); await shot('04_release_gate_blocked_cambridge');
  await p.goto(GATE + '/'); await fill(p, { ...newton, address: '1 Beacon St', municipality: 'Other' });
  await p.click('button[type=submit]'); await shot('05_unsupported_market');
  await p.goto(GATE + '/'); await fill(p, { ...newton, gfa: '2000', prov: '' });
  await p.click('button[type=submit]'); await shot('06_input_validation_error');
  await p.goto(GATE + '/samples/22-lake-ave-newton.html'); await shot('07_sample_report_preview_first_screen', false);

  await p.goto(TEST + '/'); await shot('08_test_mode_landing');
  await fill(p, newton); await p.click('button[type=submit]'); await shot('09_mock_checkout_awaiting_payment');
  await p.click('text=Simulate payment'); await shot('10_order_confirmation_status_paid');
  await b.close();
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  await run('desktop', { viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
  await run('mobile', { ...devices['iPhone 13'] });
  fs.writeFileSync(path.join(OUT, 'storefront_copy.json'), JSON.stringify(copy, null, 1));
  console.log('captured', Object.keys(copy).length, 'screens x 2 layouts');
})();
