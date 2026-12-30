// A request in flight can delay replacement of the old Home Screen worker.
let activated = false;
addEventListener('install', async () => {
  for (let i = 0; i < 28 && !activated; i++) {
    skipWaiting();
    await new Promise(resolve => setTimeout(resolve, 1000));
  }
});

// Leave saved games, the Unity player and open gallery tabs alone.
addEventListener('activate', event => event.waitUntil(retire()));
async function retire() {
  activated = true;
  await caches.delete('mythos-home').catch(() => {});
  await registration.unregister();
  const root = new URL(registration.scope).pathname;
  for (const tab of await clients.matchAll({ type: 'window', includeUncontrolled: true })) {
    const path = new URL(tab.url).pathname;
    if (path === root || path === root + 'index.html') await tab.navigate(tab.url).catch(() => {});
  }
}
