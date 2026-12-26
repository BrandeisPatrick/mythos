// Opens the public game like a phone, starts a duel and says what went wrong: node tools/online.mjs   (picture in build/online.png)
import fs from 'node:fs';
import { createRequire } from 'node:module'; import { execSync } from 'node:child_process'; import path from 'node:path';
const req = createRequire(import.meta.url); let pw; try { pw = req('playwright'); } catch { pw = req(path.join(execSync('npm root -g').toString().trim(), 'playwright')); }
const b = await pw.chromium.launch({ proxy: process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY } : undefined }), c = await b.newContext({ viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true }), p = await c.newPage(), errs = [];
p.on('pageerror', (e) => errs.push(e.message)); p.on('response', (r) => r.status() >= 400 && errs.push(r.status() + ' ' + r.url()));
const t = Date.now(); await p.goto('https://brandeispatrick.github.io/mythos/?tier=weak', { timeout: 40000 }); await p.waitForFunction(() => window.game, null, { timeout: 30000 }); await p.waitForTimeout(2500); console.log('home', Date.now() - t, 'ms');
await p.evaluate(() => document.querySelector('#play').click()); await p.waitForFunction(() => window.game?.d && document.querySelectorAll('#hand button').length > 3 && !game.busy, null, { timeout: 60000 }).then(() => console.log('duel', Date.now() - t, 'ms'), (e) => errs.push('no duel: ' + e.message.slice(0, 80)));
fs.mkdirSync('build', { recursive: true }); await p.screenshot({ path: 'build/online.png' }); console.log('errors', errs.slice(0, 5)); await b.close(); process.exit(errs.length ? 1 : 0);
