const { chromium } = require('playwright');
const { resolve } = require('node:path'),
  { pathToFileURL } = require('node:url');
const { readdirSync } = require('node:fs');
const assert = require('node:assert/strict');
const site = resolve(__dirname, '..');
const pages = [
  ...readdirSync(site).filter((x) => x.endsWith('.html')),
  ...readdirSync(resolve(site, 'integrations')).map((x) => 'integrations/' + x),
];
const url = (f) => pathToFileURL(resolve(site, f)).href;
const issues = [];

(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.VISIBLE_TEST_BROWSER,
    headless: true,
  });
  try {
    const context = await browser.newContext({ reducedMotion: 'reduce' });
    await context.route('**/*', (r) => {
      if (!r.request().url().startsWith('file:')) {
        issues.push(['outside request', new URL(r.request().url()).host]);
        return r.abort();
      }
      return r.continue();
    });
    const page = await context.newPage();
    page.on('pageerror', (e) => issues.push(['runtime', e.message]));
    await page.addInitScript(() => {
      Object.defineProperty(navigator, 'clipboard', {
        value: {
          writeText: async (text) => {
            window.copied = text;
          },
        },
      });
    });
    for (const file of pages) {
      await page.goto(url(file));
      await page.addScriptTag({ path: require.resolve('axe-core/axe.min.js') });
      await page.evaluate(() => document.fonts.ready);
      for (const width of [320, 360, 390, 428, 768, 820, 900, 1024, 1280, 1440]) {
        await page.setViewportSize({ width, height: 900 });
        const layout = await page.evaluate(() => ({
          overflow: document.documentElement.scrollWidth > window.innerWidth,
          clipping: [...document.querySelectorAll('main *:not(.sr-only),header *,footer *')]
            .filter((el) => {
              const head = el.closest('thead');
              // Ignore only the mobile header that is hidden visually for screen readers.
              if (head && getComputedStyle(head).clipPath !== 'none') return false;
              // The dotted paper decoration extends beyond the card. Check actual children.
              if (el.matches('.hero, .sample') && getComputedStyle(el).overflowX === 'visible') {
                const b = el.getBoundingClientRect();
                return [...el.children].some(
                  (child) => child.getBoundingClientRect().right > b.right + 1,
                );
              }
              return (
                el.clientWidth > 0 &&
                el.scrollWidth > el.clientWidth + 2 &&
                getComputedStyle(el).display !== 'inline'
              );
            })
            .slice(0, 5)
            .map((el) => el.className || el.tagName),
          headings: document.querySelectorAll('h1').length,
        }));
        if (layout.overflow || layout.clipping.length || layout.headings !== 1)
          issues.push([file, width, layout]);
        if ([390, 1280].includes(width)) {
          const failures = await page.evaluate(async () => {
            const r = await axe.run(document, {
              runOnly: {
                type: 'tag',
                values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'],
              },
            });
            return r.violations.map((v) => [
              v.id,
              v.impact,
              v.nodes.length,
              v.nodes[0].target,
              v.nodes[0].failureSummary,
            ]);
          });

          if (failures.length) issues.push([file, width, failures]);
        }
      }
      if (file === 'index.html') {
        for (const w of [320, 1280]) {
          await page.setViewportSize({ width: w, height: 900 });
          for (let i = 0; i < 3; i++) {
            await page.locator('[data-demo="' + i + '"]').click();
            assert.equal(await page.locator('.stamp').innerText(), ['BLOCK', 'MASK', 'GAP'][i]);
            assert.equal(await page.locator('.choices [aria-pressed="true"]').count(), 1);
            assert.ok(
              (await page.locator('#sample-guide').getAttribute('href')).endsWith(
                ['claude-code.html', 'vscode.html', 'copilot.html'][i],
              ),
            );
          }
          assert.equal(
            await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth),
            false,
          );
        }
        for (let [filter, n] of [
          ['pending', 1],
          ['observed', 4],
          ['all', 5],
        ]) {
          await page.locator('[data-filter="' + filter + '"]').click();
          assert.equal(await page.locator('tbody tr:visible').count(), n);
        }
      }
      if (file === 'preview.html') {
        await page.locator('[name="os"]').selectOption({ index: 3 });
        await page.locator('[name="role"]').selectOption({ index: 1 });
        await page.locator('[name="tool"]').selectOption({ index: 4 });
        let formUrl = new URL(await page.locator('#interest').getAttribute('href'));
        assert.equal(
          formUrl.origin + formUrl.pathname,
          'https://github.com/guardtrellis/guardtrellis/issues/new',
        );
        assert.match(formUrl.searchParams.get('title'), /VS Code on Linux arm64/);
        assert.equal(formUrl.searchParams.get('body'), await page.locator('#draft').textContent());
        await page.locator('button.copy').click();
        assert.equal(await page.evaluate(() => window.copied), formUrl.searchParams.get('body'));
      }
      if (file === 'sdk.html') {
        for (let name of ['windows', 'linux', 'mac']) {
          await page.locator('[data-platform="' + name + '"]').click();
          assert.equal(await page.locator('[data-commands]:visible').count(), 2);
          await page.locator('#install button.copy:visible').click();
          assert.match(await page.evaluate(() => window.copied), /guardtrellis==0.2.1$/);
        }
        await page.locator('#local .code button.copy').first().click();
        assert.match(await page.evaluate(() => window.copied), /guardtrellis/);
      }
      console.log('completed', file);
    }
    const noScript = await browser.newPage({ javaScriptEnabled: false });
    await noScript.route('**/*', (r) =>
      r.request().url().startsWith('file:') ? r.continue() : r.abort(),
    );
    await noScript.goto(url('index.html'));
    assert.equal(await noScript.locator('tbody tr:visible').count(), 5);
    await noScript.goto(url('sdk.html'));
    assert.equal(await noScript.locator('[data-commands]:visible').count(), 6);
    await noScript.goto(url('preview.html'));
    assert.equal(await noScript.locator('noscript a').count(), 1);
    await noScript.close();
    console.log(
      '100 viewport and 20 axe checks, example tabs, filters, copy, OS switcher, public draft and no-JS fallback. Issues',
      issues.length,
    );

    assert.deepEqual(issues, []);
  } finally {
    await browser.close();
  }
})();
