// The way back for the version on the Home Screen. `HOME_STOP=1 bash tools/release.sh` puts this file in the place of sw.js and leaves kept.json out (tools/site.mjs).
// Every phone looks at sw.js again with each start. This one throws the kept files away, signs itself off and opens the page anew, plain from the website. The saved duel stays.
addEventListener('install', () => skipWaiting());
addEventListener('activate', (e) => e.waitUntil((async () => {
  await caches.delete('mythos-home').catch(() => {}); await registration.unregister();
  for (const c of await clients.matchAll({ type: 'window', includeUncontrolled: true })) await c.navigate(c.url).catch(() => {});
})()));
