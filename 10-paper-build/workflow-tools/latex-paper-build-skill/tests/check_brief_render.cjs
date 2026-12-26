// Optional offline check for the documented HTML fixture. No browser downloads.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require(process.env.RUNTIME_NODE_MODULES
  ? path.join(process.env.RUNTIME_NODE_MODULES, 'playwright') : 'playwright');

const source = fs.readFileSync(path.resolve(__dirname,
  '../../../figures-and-reports/research-html-report/SKILL.md'), 'utf8');
const html = source.match(/```html\s*(<!doctype html>[\s\S]*?<\/html>)\s*```/i)[1];

async function inspect(page) {
  return page.evaluate(async () => {
    await document.fonts.ready;
    const rect = el => el.getBoundingClientRect();
    const glyphs = [...document.querySelectorAll('math mi, math mn, math mo')];
    const hidden = glyphs.filter(el => {
      const r = rect(el);
      if (!r.width || !r.height || r.left < -0.5 || r.right > innerWidth + 0.5) return true;
      for (let p = el; p; p = p.parentElement) {
        const s = getComputedStyle(p);
        if (s.visibility !== 'visible' || Number(s.opacity) === 0) return true;
      }
      return false;
    });
    const fractions = [...document.querySelectorAll('mfrac')];
    const powers = [...document.querySelectorAll('msubsup')];
    const tables = [...document.querySelectorAll('mtable')];
    return {
      glyphs: glyphs.length, hidden: hidden.length,
      overflow: document.documentElement.scrollWidth > innerWidth,
      stacked: fractions.length > 0 && fractions.every(el =>
        rect(el.firstElementChild).bottom <= rect(el.lastElementChild).top) &&
        powers.length > 0 && powers.every(el => {
          const [base, lower, upper] = [...el.children].map(rect);
          return lower.top > base.top && upper.top < base.top;
        }) && tables.length > 0 && tables.every(el =>
          rect(el.firstElementChild).bottom <= rect(el.lastElementChild).top)
    };
  });
}

async function main() {
  const browser = await chromium.launch({headless: true, executablePath: process.env.CHROME_PATH || undefined});
  try {
    const page = await browser.newPage({offline: true, javaScriptEnabled: false, serviceWorkers: 'block'});
    const requests = [];
    page.on('request', request => requests.push(request.url()));
    const results = [];
    for (const [media, width] of [['screen', 320], ['screen', 360], ['screen', 1040], ['print', 650]]) {
      await page.emulateMedia({media});
      await page.setViewportSize({width, height: 850});
      await page.setContent(html);
      const result = await inspect(page);
      results.push({media, width, ...result});
      assert.ok(result.glyphs && !result.hidden && !result.overflow && result.stacked, JSON.stringify(results));
    }
    // Negative controls keep the whole MathML tree intact.
    for (const css of ['visibility:hidden', 'opacity:0', 'display:none']) {
      await page.setContent(html.replace('</style>', 'math{' + css + '}</style>'));
      const result = await inspect(page);
      assert.ok(result.glyphs && result.hidden === result.glyphs, css);
    }
    assert.deepEqual(requests, []);
    console.log(JSON.stringify({browser: browser.version(), results, hiddenControls: 3}));
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
