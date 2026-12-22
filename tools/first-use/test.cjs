// Optional browser checks. No remote navigation or real participant data.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { join } = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.VISIBLE_TEST_BROWSER });
  const errors = [];
  try {
    const page = await browser.newPage({ reducedMotion: 'reduce' });
    page.setDefaultTimeout(6000);
    page.on('pageerror', (e) => errors.push(e.message));
    const file = pathToFileURL(join(__dirname, 'index.html')).href;
    await page.route('**/*', (r) => {
      if (r.request().url() === file) return r.continue();
      errors.push('Unexpected network request');
      return r.abort();
    });
    await page.goto(file);
    await page.addScriptTag({ path: require.resolve('axe-core/axe.min.js') });
    async function inspect() {
      for (const width of [320, 390, 768, 980, 1220]) {
        await page.setViewportSize({ width, height: 900 });
        assert.equal(
          await page.evaluate(() => document.documentElement.scrollWidth > innerWidth),
          false,
        );
        if (width === 390 || width === 1220) {
          const failures = await page.evaluate(async () =>
            (await axe.run()).violations.map((v) => [v.id, v.nodes[0].target]),
          );
          assert.deepEqual(failures, []);
        }
      }
    }
    const select = (id, value) => page.selectOption('#' + id, value);
    async function setup(route, host = 'Claude Code', policy = 'privacy') {
      await select('host', host);
      await page.fill('#client', '2.1.335');
      await select('os', 'macOS arm64');
      await page.fill('#osVersion', '27.0.1');
      await page.fill('#version', '0.3.0');
      await select('policy', policy);
      await select('route', route);
      await select('channel', host === 'VS Code' ? 'VSIX' : 'Install script');
      await select('action', host === 'VS Code' ? 'Editor draft' : 'Prompt');
      await page.fill('#commit', 'a'.repeat(40));
      await page.fill('#digest', 'b'.repeat(64));
    }
    async function run(ms, offset = 0) {
      // Set both clocks explicitly so a test does not have to wait five minutes.
      await page.evaluate(() => {
        window.now = 0;
        window.skew = 0;
        Date.now = () => 1797955200000 + window.now + window.skew;
        performance.now = () => window.now;
      });
      await page.focus('#start');
      await page.keyboard.press('Enter');
      assert.ok(await page.locator('#host').isDisabled());
      assert.equal(await page.evaluate(() => document.activeElement.id), 'stop');
      await page.evaluate(
        ([ms, offset]) => {
          window.now = ms;
          window.skew = offset;
        },
        [ms, offset],
      );
      await page.keyboard.press('Enter');
      assert.equal(await page.evaluate(() => document.activeElement.id), 'verified');
      assert.ok(await page.isDisabled('#save'));
      await select('verified', 'yes');
      await select('clean', 'yes');
      await select('outcome', 'block');
    }
    async function reset() {
      page.once('dialog', (d) => d.accept());
      await page.click('#newTrial');
      assert.equal(await page.inputValue('#commit'), '');
      assert.ok(await page.isDisabled('#save'));
    }
    const status = () => page.textContent('#status');
    await inspect();
    await setup('download');
    await page.fill('#digest', 'invalid');
    await page.click('#start');
    assert.ok(await page.isDisabled('#stop'));
    await page.fill('#digest', 'b'.repeat(64));
    await run(299999);
    assert.match(await status(), /Under five/);
    await select('restart', 'As expected');
    await page.locator('summary').click();
    await inspect();
    const [download] = await Promise.all([page.waitForEvent('download'), page.click('#save')]);
    const record = JSON.parse(fs.readFileSync(await download.path(), 'utf8'));
    assert.equal(record.elapsedMs, 299999);
    assert.equal(record.action, 'Prompt');
    assert.equal(record.channel, 'Install script');
    assert.equal(record.restart, 'As expected');
    assert.equal(record.source, 'manual observation');
    assert.deepEqual(record, JSON.parse(await page.textContent('#record')));
    await select('verified', 'no');
    assert.match(await status(), /verification incomplete/);
    await select('clean', 'no');
    await select('outcome', 'warn');
    assert.match(await status(), /No successful control.*No confirmed block/);
    await reset();
    await setup('manager');
    await run(300000);
    assert.match(await status(), /target missed/);
    await reset();
    await setup('offline', 'VS Code', 'audit');
    await run(12000, 5000);
    assert.match(await status(), /Clock changed.*Partial journey.*Audit.*editor/);
    await reset();
    assert.deepEqual(errors, []);
    console.log(
      'First-use form passed layout, axe, timing, incomplete controls, reset and JSON export.',
    );
  } finally {
    await browser.close();
  }
})();
