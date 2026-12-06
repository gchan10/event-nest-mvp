// Capture the storefront purchase workflow (desktop + mobile) and its visible copy.
// Usage: node qa_storefront_capture.cjs <gate_base_url> <testmode_base_url> <out_dir>
// Both servers replay recorded address lookups; the gate server enforces the release gate, the test-mode
// server bypasses it (and labels every page TEST MODE) so the later steps can be shown.
const { chromium, devices } = require('playwright');
const fs = require('fs');
const path = require('path');

const [GATE, TEST, OUT] = process.argv.slice(2);
const copy = {};

async function start(p, base, address, town) {
  await p.goto(base + '/');
  await p.fill('input[name=address]', address);
  await p.selectOption('select[name=municipality]', town);
}

async function details(p, o) {
  await p.check(`input[name=project_type][value=${o.type}]`);
  await p.fill('input[name=proposed_sqft]', o.size);
  await p.check(`input[name=gfa_known][value=${o.gfa ? 'yes' : 'no'}]`);
  await p.fill('input[name=principal_gfa_sqft]', o.gfa || '');
  if (o.prov !== undefined) await p.selectOption('select[name=gfa_provenance]', o.prov);
  await p.fill('textarea[name=notes]', o.notes || '');
  await p.fill('input[name=email]', 'owner@example.com');
}

async function run(layout, ctxOpts) {
  const b = await chromium.launch();
  const ctx = await b.newContext(ctxOpts);
  const p = await ctx.newPage();
  const shot = async (name, full = true) => {
    await p.screenshot({ path: path.join(OUT, `${layout}_${name}.png`), fullPage: full });
    if (layout === 'desktop') copy[name] = { url: p.url().replace(/\/(order|intake)\/[^/]+/, '/$1/<id>'), text: await p.innerText('body') };
  };
  const submit = () => p.click('main button[type=submit]');

  // Release gate enforced (current configuration)
  await p.goto(GATE + '/'); await shot('01_landing');
  await start(p, GATE, '22 Lake Ave', 'Newton'); await p.locator('#start').scrollIntoViewIfNeeded(); await shot('02_address_entry', false);
  await submit(); await shot('03_address_verified_gate_closed');
  await start(p, GATE, '33 Schol St', 'Newton'); await submit(); await shot('04_address_not_verified_misspelling');
  await start(p, GATE, '1 Main St', 'Newton'); await submit(); await shot('05_address_other_municipality');
  await start(p, GATE, '1 Beacon St', 'Other'); await submit(); await shot('06_unsupported_market');

  // Test mode: the full flow
  await start(p, TEST, '22 Lake Ave', 'Newton'); await submit(); await shot('07_property_found_project_form');
  await details(p, { type: 'internal', size: '600', gfa: '', prov: '' });
  await p.check('input[name=gfa_known][value=yes]'); await submit(); await shot('08_project_form_validation');
  await details(p, { type: 'internal', size: '600', gfa: '2364', prov: 'assessor_record', notes: 'Basement conversion; no exterior changes planned yet.' });
  await submit(); await shot('09_review_includes_excludes_terms');
  await p.check('input[name=accept]'); await submit(); await shot('10_mock_checkout');
  await p.click('text=Simulate payment'); await shot('11_order_confirmation');
  await start(p, TEST, '90 Gore St', 'Cambridge'); await submit();
  await details(p, { type: 'attached', size: '900', gfa: '' }); await submit(); await shot('12_review_cambridge_disclosure');

  for (const [n, u] of [['13_refund_policy_draft', '/refund'], ['14_terms_draft', '/terms'], ['15_privacy_draft', '/privacy']]) {
    await p.goto(GATE + u); await shot(n);
  }
  await b.close();
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  await run('desktop', { viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
  await run('mobile', { ...devices['iPhone 13'] });
  fs.writeFileSync(path.join(OUT, 'storefront_copy.json'), JSON.stringify(copy, null, 1));
  console.log('captured', Object.keys(copy).length, 'screens x 2 layouts');
})();
