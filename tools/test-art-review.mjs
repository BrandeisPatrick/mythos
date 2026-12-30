// node tools/test-art-review.mjs [generated-folder|https://host/art/] [screenshots]
// Use two clean profiles so the import cannot pass by reading the original browser's picks.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import {chromium} from 'playwright';

const [source='build/approved/art', out='build/approved/gallery-qa'] = process.argv.slice(2);
fs.mkdirSync(out, {recursive:true});
const file = name => path.join(out, name);
const remote = source.startsWith('https://');
const root = path.resolve(source);
const types = {'.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.json':'application/json',
  '.webp':'image/webp', '.svg':'image/svg+xml', '.woff2':'font/woff2', '.ttf':'font/ttf'};
const server = http.createServer((req,res) => {
  const name = new URL(req.url, 'http://localhost').pathname;
  const f = path.resolve(root, '.' + (name === '/' ? '/index.html' : name));
  if (!f.startsWith(root + path.sep) || !fs.statSync(f,{throwIfNoEntry:false})?.isFile()) {
    res.writeHead(404);
    return res.end();
  }
  res.setHeader('content-type', types[path.extname(f)] || 'application/octet-stream');
  fs.createReadStream(f).pipe(res);
});

let browser, page, url, cards, touch, revision;
const failures = [], screens = [];
const earlier = '[data-edition="earlier"]', approved = '[data-edition="approved"]';
const note = '=Check the "rim", please.\nKeep the pose.';
const at = selector => page.locator(selector);
const press = selector => touch ? at(selector).tap() : at(selector).click();
const text = async (selector, expected) => assert.equal(await at(selector).innerText(), expected, selector);
const ready = async () => {
  await at('#studio').waitFor();
  await page.evaluate(async () => {
    await document.fonts.ready;
    await Promise.all([...document.querySelectorAll('.art img')].map(img => img.decode()));
  });
};
async function profile(width,height,mobile) {
  if (page) await page.context().close();
  touch = mobile;
  page = await browser.newPage({viewport:{width,height}, hasTouch:mobile, isMobile:mobile, acceptDownloads:true});
  page.setDefaultTimeout(remote ? 30000 : 10000);
  page.on('pageerror', e => failures.push(e.message));
  page.on('crash', () => failures.push('Browser page crashed'));
  page.on('console', m => {
    if (m.type() === 'error' || /failed to decode|OTS parsing error/i.test(m.text())) failures.push(m.text());
  });
  page.on('response', r => {
    if (r.status() >= 400) failures.push(r.status() + ' ' + r.url());
  });
  page.on('requestfailed', r => {
    // Changing a filter discards pending lazy thumbnails. Visible paintings must decode in ready().
    if (r.resourceType() === 'image' && r.failure()?.errorText === 'net::ERR_ABORTED') return;
    failures.push(r.failure()?.errorText + ' ' + r.url());
  });
  const [index] = await Promise.all([
    page.waitForResponse(r => new URL(r.url()).pathname.endsWith('/cards.json')),
    page.goto(url)
  ]);
  revision=new URL(index.url()).search;
  assert.match(revision,/^\?v=[a-f0-9]{16,64}$/);
  assert.equal(await at('script[type="module"]').getAttribute('src'),'gallery.js'+revision);
  assert.equal(await at('link[rel="stylesheet"]').getAttribute('href'),'gallery.css'+revision);
  const rows = await index.json();
  if (cards) assert.deepEqual(rows, cards);
  cards = rows;
  assert.equal(cards.length, 227);
  for (const field of ['id','version']) assert.equal(new Set(cards.map(c => c[field])).size, 227);
  await ready();
  assert.equal(await at('#decks button').count(), 24);
  await count(0);
}
async function count(n) {
  await text('#count', n + ' / 227');
  assert.equal(await at('progress').evaluate(p => p.value), n);
}
async function current(card, choice='') {
  await ready();
  assert.equal(new URL(page.url()).hash, '#' + card.id);
  await text('#title', card.name);
  for (const [kind,selector] of [['earlier',earlier],['approved',approved]]) {
    assert.equal(await at(selector + ' img').getAttribute('src'), 'cards/' + card.id + '-' + kind + '.webp'+revision);
    assert.equal(await at(selector + ' .art').getAttribute('aria-pressed'), String(choice === kind));
  }
  assert.equal(await at('#redo').getAttribute('aria-pressed'), String(choice === 'redraw'));
  assert.equal(await at('#reset').isDisabled(), !choice);
}
async function shot(name) {
  await ready();
  const issues = await page.evaluate(() => {
    const problems = [];
    const dialog = document.querySelector('dialog[open]');
    const container = dialog || document.documentElement;
    if (container.scrollWidth > container.clientWidth + 1) problems.push('horizontal overflow');
    if (dialog) return problems;
    const nodes = document.querySelectorAll('header button, #index, #pair button, footer button, .choice, h1, .identity');
    for (const el of nodes) {
      if (el.hidden) continue;
      const r = el.getBoundingClientRect(), name = el.id || el.className || el.tagName;
      if (!r.width || !r.height || r.x < -1 || r.right > innerWidth + 1 ||
          r.y < -1 || r.bottom > innerHeight + 1) problems.push(name + ' outside viewport');
      if (!el.matches('button:enabled')) continue;
      const hit = document.elementFromPoint(r.x+r.width/2, r.y+r.height/2);
      if (!el.contains(hit)) problems.push(name + ' covered at centre');
    }
    const index = document.querySelector('#index').getBoundingClientRect();
    for (const el of document.querySelectorAll('h1, .identity')) {
      const r = el.getBoundingClientRect();
      if (r.left < index.right && index.left < r.right && r.top < index.bottom && index.top < r.bottom)
        problems.push('Card index overlaps ' + el.className + el.tagName);
    }
    return problems;
  });
  failures.push(...issues.map(s => name + ' ' + s));
  await page.screenshot({path:file(name + '.png'),scale:'css'});
  screens.push(name);
}
async function zoom() {
  await press(earlier + ' .enlarge');
  const image = at('#zoom img');
  await image.evaluate(img => img.decode());
  assert.equal(await image.getAttribute('src'), await at(earlier + ' img').getAttribute('src'));
  await press('#zoom');
  assert.ok(await at('#pan').evaluate(p => p.scrollWidth > p.clientWidth || p.scrollHeight > p.clientHeight));
  await press('#switch');
  await image.evaluate(img => img.decode());
  assert.equal(await image.getAttribute('src'), await at(approved + ' img').getAttribute('src'));
  await press('#large .exit');
}
async function tiles(n) {
  await text('#browseTitle','Browse cards · ' + n);
  assert.equal(await at('#results .tile').count(),n);
}
async function download(selector) {
  const [d] = await Promise.all([page.waitForEvent('download'),press(selector)]);
  const f = file(d.suggestedFilename());
  await d.saveAs(f);
  return f;
}
async function upload(data) {
  const [picker] = await Promise.all([page.waitForEvent('filechooser'),press('#openFile')]);
  await picker.setFiles(data);
}
async function test() {
  await profile(1440,900,false);
  const [first,second,third] = cards;
  if (!remote) for (const card of cards) for (const edition of ['earlier','approved']) {
    const name = card.id + '-' + edition + '.webp';
    assert.ok(fs.statSync(path.join(root,'cards',name)).size > 0, name);
  }
  await current(first);
  assert.equal(await at('.brand').getAttribute('href'),'../unity/');
  let unblock;
  const held = new Promise(resolve => { unblock = resolve; });
  const delayed = '**/cards/' + second.id + '-approved.webp'+revision;
  await page.route(delayed, async route => { await held; await route.continue(); }, {times:1});
  await press('#next');
  await page.keyboard.press('1');
  await count(0);
  assert.ok(await at('#redo').isDisabled());
  assert.ok(await at(approved + ' .enlarge').isDisabled());
  unblock();
  await current(second);
  const corrupt = '**/cards/' + third.id + '-earlier.webp'+revision;
  await page.route(corrupt, route => route.fulfill({contentType:'image/webp',body:Buffer.from('truncated')}), {times:1});
  await press('#next');
  await at('#retry').waitFor();
  assert.ok(await at(earlier + ' .art').isDisabled());
  await press('#retry');
  await current(third);
  assert.ok(await at('#retry').isHidden());
  await press('#previous');
  await current(second);
  await press('#previous');
  await current(first);
  await press(earlier + ' .art');
  await press('#note');
  await at('#words').fill(note);
  await press('#saveNote');
  await current(first,'earlier');
  await count(1);
  await shot('desktop');
  await zoom();
  await page.setViewportSize({width:1280,height:720});
  await shot('wide');
  await press('#next');
  await press(approved + ' .art');
  await current(second,'approved');
  await page.keyboard.press('ArrowLeft');
  await current(first,'earlier');
  await press('#continue');
  await current(third);
  await press('#redo');
  await count(3);
  // A bare link must resume the saved card without a fragment from the previous page.
  await page.goto('about:blank');
  await page.goto(url);
  await current(third,'redraw');
  await count(3);
  await press('#browse');
  await tiles(227);
  for (const [status,n] of [['open',224],['earlier',1],['approved',1],['redraw',1],['note',1]]) {
    await at('#status').selectOption(status);
    await tiles(n);
  }
  await press('.tile');
  await current(first,'earlier');
  await press('#reset');
  await current(first);
  await count(2);
  await press('#note');
  assert.equal(await at('#words').inputValue(), note);
  await press('#cancelNote');
  await page.keyboard.press('1');
  await count(3);
  await press('#browse');
  await at('#find').fill('Hallowed Ground');
  await tiles(23);
  await at('#groups').selectOption('Dino');
  await tiles(1);
  await press('.tile');
  const dino = cards.find(c => c.deck === 'Dino' && c.name === 'Hallowed Ground');
  await current(dino);
  for (const side of [earlier, approved]) {
    const spell = await at(side + ' img').evaluate(img => {
      const canvas = document.createElement('canvas');
      canvas.width = 130;
      canvas.height = 176;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
      // The gallery leaves 15 units of transparent clearance around the print.
      const pixel = (x,y) => ctx.getImageData(x+15,y+15,1,1).data;
      return {
        clear: [[4,8],[4,118],[96,118]].every(([x,y]) => pixel(x,y)[3] < 20),
        window: pixel(50,49)[3] > 245 && pixel(50,96)[1] > 160,
        diamond: pixel(45,118)[1] > 155 && pixel(50,118)[1] < 70
      };
    });
    assert.deepEqual(spell, {clear:true, window:true, diamond:true}, side + ' spell frame');
  }
  await shot('spell-dino');
  await press('#index');
  await tiles(cards.filter(c => c.deck === 'Dino').length);
  await at('.tile img').first().evaluate(img => img.decode());
  await shot('browse-dino');
  await press('#library .exit');
  await press('#records');
  assert.deepEqual(await at('#breakdown b').allTextContents(), ['1','1','1','224']);
  const json = await download('#saveFile');
  const backup = JSON.parse(fs.readFileSync(json,'utf8'));
  assert.equal(backup.last,dino.id);
  assert.deepEqual(backup.cards.map(c => c.id), cards.map(c => c.id));
  assert.deepEqual(backup.cards.slice(0,3).map(c => c.choice), ['earlier','approved','redraw']);
  assert.equal(backup.cards[0].note,note);
  const csv = fs.readFileSync(await download('#csv'),'utf8');
  assert.ok(csv.includes(`"'${note.replaceAll('"','""')}"`), 'CSV note escaping');

  await profile(390,844,true);
  await press('#records');
  await upload({name:'stale.json',mimeType:'application/json',
    buffer:Buffer.from(JSON.stringify({...backup,cards:[{...backup.cards[0],version:'old'}]}))});
  await at('#importStatus').filter({hasText:/No choices were changed/}).waitFor();
  assert.ok(await at('#confirm').isHidden());
  await upload(json);
  await at('#confirm').waitFor();
  await count(0);
  await shot('import');
  await press('#confirm');
  await current(dino);
  await count(3);
  await press('#browse');
  await at('#status').selectOption('note');
  await tiles(1);
  await press('.tile');
  await current(first,'earlier');
  await press('#note');
  assert.equal(await at('#words').inputValue(),note);
  await press('#cancelNote');
  await at('#notice').waitFor({state:'hidden'});
  await shot('phone-portrait');
  await zoom();
  await press('#next');
  await current(second,'approved');
  await press('#next');
  await current(third,'redraw');
  const longest = cards.reduce((a,b) => a.name.length >= b.name.length ? a : b);
  await page.goto(url + '#' + longest.id);
  await at('#title').filter({hasText:longest.name}).waitFor();
  await current(longest);
  for (const [width,height] of [[844,390],[667,375],[568,320],[360,740]]) {
    await page.setViewportSize({width,height});
    await shot('phone-' + width + 'x' + height);
    await press(approved + ' .art');
    await current(longest,'approved');
    await press('#reset');
    await count(3);
  }
  // Fill every remaining slot through the normal import dialog and exercise the end of the queue.
  const all = backup.cards.map(row => row.choice ? row : {...row,choice:'approved'});
  const last = cards.at(-1);
  await press('#records');
  await upload({name:'complete.json',mimeType:'application/json',
    buffer:Buffer.from(JSON.stringify({...backup,last:last.id,cards:all}))});
  await press('#confirm');
  await current(last,'approved');
  await count(227);
  await page.reload();
  await current(last,'approved');
  await count(227);
  await press('#continue');
  await at('#summary').waitFor();
  assert.deepEqual(await at('#breakdown b').allTextContents(), ['1','225','1','0']);
}
try {
  if (!remote) {
    assert.ok(fs.existsSync(path.join(root, 'cards.json')), 'Build the gallery with node tools/art-review.mjs ' + source);
    await new Promise((ok,fail) => server.once('error',fail).listen(0,'127.0.0.1',ok));
  }
  const address = new URL(remote ? source : 'http://127.0.0.1:' + server.address().port + '/');
  address.hash = '';
  if (!address.pathname.endsWith('/') && !address.pathname.endsWith('.html')) address.pathname += '/';
  url = address.href;
  browser = await chromium.launch({args:['--num-raster-threads=2','--mute-audio']});
  await test();
} catch (e) {
  failures.push(e.stack);
  if (page && !page.isClosed()) await page.screenshot({path:file('failure.png'),timeout:3000}).catch(() => {});
} finally {
  await browser?.close();
  if (server.listening) { server.closeAllConnections(); server.close(); }
  fs.writeFileSync(file('report.json'),JSON.stringify({source,screens,failures},null,2) + '\n');
}
if (failures.length) { console.error(failures); process.exitCode = 1; }
else console.log('ok  227 card comparisons, 24 groups, filters, notes, resume, zoom, CSV and JSON transfer,',screens.length,'screens');
