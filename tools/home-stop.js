// The way back for the version on the Home Screen. `HOME_STOP=1 bash tools/release.sh` puts this file in the place of sw.js and leaves kept.json out (tools/site.mjs).
// Every phone looks at sw.js again with each start. This one throws the kept files away, signs itself off and opens the page anew, plain from the website. The saved duel stays.
// It takes over when the keeper of before has no work left. Chromium tries that once, and when a file is asked for in that very moment the try is lost: so it is asked for again every second.
let here = false; const over = async () => { for (let i = 0; i < 28 && !here; i++) { skipWaiting(); await new Promise((ok) => setTimeout(ok, 1000)); } };
addEventListener('install', () => { over(); });
addEventListener('activate', (e) => e.waitUntil((async () => {
  here = true; await caches.delete('mythos-home').catch(() => {}); await registration.unregister();
  for (const c of await clients.matchAll({ type: 'window', includeUncontrolled: true })) await c.navigate(c.url).catch(() => {});
})()));
