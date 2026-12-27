/*
 * Drives the built app in a real browser from a blank page to an exported essay,
 * against the stand-in host in host.js. Run with `npm run e2e` after `npm run build`.
 */
const { spawn } = require('node:child_process');
const path = require('node:path');
const { chromium } = require('playwright');

const ROOT = path.join(__dirname, '..');
const URL = 'http://localhost:4173/';
const SHOTS = path.join(__dirname, 'shots');
const MOD = 'ControlOrMeta';

const results = [];
function check(name, ok, detail = '') {
  results.push({ name, ok });
  console.log(`${ok ? 'ok  ' : 'FAIL'}  ${name}${ok || !detail ? '' : `  (${detail})`}`);
}

async function waitForServer() {
  for (let i = 0; i < 60; i++) {
    try {
      if ((await fetch(URL)).ok) return;
    } catch {}
    await new Promise((done) => setTimeout(done, 250));
  }
  throw new Error('the preview server did not start');
}

async function main() {
  // Started without npx, so that stopping it stops the server itself and not only its launcher.
  const vite = path.join(ROOT, 'node_modules/vite/bin/vite.js');
  const server = spawn(process.execPath, [vite, 'preview', '--port', '4173', '--strictPort'], { cwd: ROOT, stdio: 'ignore' });
  const browser = await chromium.launch();
  try {
    await waitForServer();
    const context = await browser.newContext({ viewport: { width: 1600, height: 950 } });
    await context.addInitScript({ path: path.join(__dirname, 'host.js') });
    const page = await context.newPage();
    const problems = [];
    page.on('console', (message) => message.type() === 'error' && problems.push(message.text()));
    page.on('pageerror', (error) => problems.push(error.message));

    await page.goto(URL);
    const body = page.locator('.page-body');
    await body.waitFor();

    // Title and first paragraph
    await page.locator('.page-title').fill('My essay');
    await page.keyboard.press('Enter');
    await page.keyboard.type('The manuscript was probably written in the fifteenth century. It has never been read.');
    check('typing lands on the page', (await body.textContent()).includes('never been read'));
    check('word count follows', (await page.locator('.status-words').textContent()).startsWith('14 words'), await page.locator('.status-words').textContent());
    check('the page list shows the title', (await page.locator('.page-row.is-active').textContent()).includes('My essay'));

    // Slash menu
    await page.keyboard.press('Enter');
    await page.keyboard.type('/');
    await page.locator('.slash-menu').waitFor();
    await page.keyboard.type('heading 2');
    await page.keyboard.press('Enter');
    await page.keyboard.type('What the pictures show');
    check('slash menu makes a heading', (await body.locator('h2').textContent()) === 'What the pictures show');
    check('the outline lists the heading', (await page.locator('.outline').textContent()).includes('What the pictures show'));

    // Markdown shortcuts
    await page.keyboard.press('Enter');
    await page.keyboard.type('- plants');
    await page.keyboard.press('Enter');
    await page.keyboard.type('stars');
    await page.keyboard.press('Enter');
    await page.keyboard.press('Enter');
    check('typing "- " starts a list', (await body.locator('ul li').count()) === 2);

    // Footnote
    await page.keyboard.type('A claim that needs a source.');
    await page.keyboard.press(`${MOD}+Alt+f`);
    await page.locator('.notes textarea').waitFor();
    await page.keyboard.type('Yale, Beinecke MS 408.');
    check('a footnote is added and numbered', (await body.locator('.footnote-ref').count()) === 1 && (await page.locator('.notes textarea').inputValue()) === 'Yale, Beinecke MS 408.');
    await page.keyboard.press('Enter');

    // Bold from the keyboard
    await page.keyboard.press('Enter');
    await page.keyboard.press(`${MOD}+b`);
    await page.keyboard.type('Bold words');
    await page.keyboard.press(`${MOD}+b`);
    check('bold works', (await body.locator('strong').textContent()) === 'Bold words');

    // Find and replace
    await page.keyboard.press(`${MOD}+f`);
    await page.locator('#find-query').fill('plants');
    await page.waitForTimeout(150);
    check('find counts matches', (await page.locator('.find-count').textContent()) === '1 of 1', await page.locator('.find-count').textContent());
    await page.locator('#find-replacement').fill('herbs');
    await page.getByRole('button', { name: 'Replace', exact: true }).click();
    check('replace changes the text', (await body.locator('ul li').first().textContent()) === 'herbs');
    await page.keyboard.press('Escape');

    // The reference sits beside the page; a passage in it can be sent to Claude.
    check('the reference is open beside the page', (await page.locator('.reference-text h1').textContent()).includes('Voynich'));
    await page.evaluate(() => {
      const paragraph = document.querySelector('.reference-text p:nth-of-type(3)');
      paragraph.scrollIntoView({ block: 'center', behavior: 'instant' });
      const range = document.createRange();
      range.selectNodeContents(paragraph);
      const selection = getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      document.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
    });
    await page.locator('.bubble .bubble-ask').click();
    await page.locator('.composer .quote-chip.from-reference').waitFor();
    check('a reference passage attaches to the question', true);
    await page.locator('#claude-question').fill('How should I open?');
    await page.keyboard.press('Enter');
    await page.locator('.proposal.kind-insert .button.is-primary').waitFor();
    await page.screenshot({ path: path.join(SHOTS, 'claude-reply.png') });
    await page.locator('.proposal.kind-insert .button.is-primary').click();
    check('an addition Claude proposes can be inserted', (await body.locator('h2').allTextContents()).includes('Why it matters'));
    const sent = await page.evaluate(() => window.__host.asked.at(-1).map((turn) => turn.content).join('\n'));
    check('Claude is sent the draft, the reference and the passage', sent.includes('never been read') && sent.includes('Shekhinah') && sent.includes('How should I open?'));

    // A passage in the draft, improved by Claude and applied.
    await body.locator('p').first().click({ clickCount: 3 });
    await page.locator('.bubble .bubble-ask').click();
    await page.locator('.composer .quote-chip.from-draft').waitFor();
    await page.locator('#claude-question').fill('Improve this.');
    await page.keyboard.press('Enter');
    await page.locator('.proposal.kind-edit .button.is-primary').waitFor();
    await page.locator('.proposal.kind-edit .button.is-primary').click();
    const first = await body.locator('p').first().textContent();
    check('an edit Claude proposes replaces the passage', first.startsWith('Radiocarbon dating places the manuscript') && first.includes('never been read'), first);
    check('the edit keeps its formatting', (await body.locator('p').first().locator('strong').count()) === 1);
    await page.keyboard.press(`${MOD}+z`);
    check('undo takes the edit back', (await body.locator('p').first().textContent()).startsWith('The manuscript was probably'), await body.locator('p').first().textContent());
    await page.keyboard.press(`${MOD}+Shift+z`);
    check('redo puts it back', (await body.locator('p').first().textContent()) === first, await body.locator('p').first().textContent());

    // Export
    for (const [label, extension] of [['Markdown', 'md'], ['Word', 'docx'], ['Web page', 'html'], ['Plain text', 'txt']]) {
      await page.getByRole('button', { name: 'More', exact: true }).click();
      await page.getByRole('menuitem', { name: 'Export' }).click();
      await page.getByRole('radio', { name: new RegExp(`^${label}`) }).click();
      await page.getByRole('button', { name: 'Download' }).click();
      await page.locator('.dialog').waitFor({ state: 'detached' });
      const file = await page.evaluate(() => window.__host.saved.at(-1));
      if (extension === 'docx') check('exports a Word file', file.filename === 'My-essay.docx' && file.head === 'PK' && file.size > 5000, JSON.stringify(file));
      if (extension === 'md') check('exports Markdown with its footnote', file.text.startsWith('# My essay') && file.text.includes('[^1]: Yale, Beinecke MS 408.') && file.text.includes('## What the pictures show'), file.text);
      if (extension === 'html') check('exports a web page', file.text.startsWith('<!DOCTYPE html>') && file.text.includes('id="fn-1"'));
      if (extension === 'txt') check('exports plain text', file.text.includes('- herbs') && file.text.includes('[1] Yale'), file.text);
    }

    // Versions
    await page.getByRole('button', { name: 'More', exact: true }).click();
    await page.getByRole('menuitem', { name: 'Version history' }).click();
    await page.locator('#version-name').fill('First draft');
    await page.getByRole('button', { name: 'Save version' }).click();
    await page.locator('.version-row', { hasText: 'First draft' }).waitFor();
    check('a named version is kept', true);
    await page.screenshot({ path: path.join(SHOTS, 'versions.png') });
    await page.keyboard.press('Escape');

    await page.screenshot({ path: path.join(SHOTS, 'wide-light.png') });

    // Saved to the account, and still there after a reload.
    await page.waitForTimeout(2600);
    check('the top bar reports the save', (await page.locator('.save-status').textContent()) === 'Saved', await page.locator('.save-status').textContent());
    const written = await body.textContent();
    await page.reload();
    await body.waitFor();
    check('the essay survives a reload', (await page.locator('.page-title').inputValue()) === 'My essay' && (await body.textContent()) === written, await body.textContent());
    check('the conversation survives a reload', (await page.locator('.message.from-writer').count()) === 2);

    // Another device: nothing stored in the browser, everything comes from the account.
    await page.evaluate(() => localStorage.clear());
    await page.reload();
    await body.waitFor();
    check('the essay opens on a device that has never seen it', (await page.locator('.page-title').inputValue()) === 'My essay' && (await body.textContent()) === written, await body.textContent());

    // Pages: new, trash, restore
    await page.getByRole('button', { name: 'New page' }).click();
    await page.locator('.page-title').fill('Second page');
    await page.waitForTimeout(600);
    check('a second page appears in the list', (await page.locator('.page-row').count()) === 2);
    await page.locator('.page-row.is-active').hover();
    await page.locator('.page-row.is-active .page-more').click();
    await page.getByRole('menuitem', { name: 'Move to trash' }).click();
    check('trashing a page returns to the other one', (await page.locator('.page-row').count()) === 1 && (await page.locator('.page-title').inputValue()) === 'My essay');
    await page.locator('.toast button').click();
    check('undo brings the page back', (await page.locator('.page-row').count()) === 2);

    // Dark theme and a phone-sized window
    await page.locator('.page-row', { hasText: 'My essay' }).locator('.page-open').click();
    await page.getByRole('button', { name: 'More', exact: true }).click();
    await page.getByRole('radio', { name: 'Dark' }).click();
    await page.keyboard.press('Escape');
    await page.screenshot({ path: path.join(SHOTS, 'wide-dark.png') });
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.screenshot({ path: path.join(SHOTS, 'laptop-dark.png') });
    await page.getByRole('button', { name: 'More', exact: true }).click();
    await page.getByRole('radio', { name: 'Light' }).click();
    await page.keyboard.press('Escape');
    await page.setViewportSize({ width: 390, height: 780 });
    await page.waitForTimeout(200);
    await page.screenshot({ path: path.join(SHOTS, 'phone.png') });
    check('on a phone a side pane covers the page', (await page.locator('.center.is-covered').count()) === 1);
    await page.getByRole('button', { name: /Reference|Claude/ }).first().click();

    // Without a host: the app still writes and saves in the browser.
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.evaluate(() => sessionStorage.setItem('host:off', '1'));
    await page.reload();
    await body.waitFor();
    await page.waitForTimeout(300);
    check('without a host the essay is still there', (await page.locator('.page-title').inputValue()) === 'My essay');
    check('without a host the page says where it is kept', (await page.locator('.storage-note').textContent()).includes('this browser'), await page.locator('.storage-note').textContent());

    check('no errors in the console', problems.length === 0, problems.join(' | '));
  } finally {
    await browser.close();
    server.kill();
  }
  const failed = results.filter((result) => !result.ok);
  console.log(`\n${results.length - failed.length} of ${results.length} checks passed`);
  process.exitCode = failed.length ? 1 : 0;
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
