/* دُكّان — أوفلاين خفيف. HTML دايماً من الشبكة الأول، والأصول المتفرّقة من الكاش. */
const V = 'dokkan-__V__';
const CORE = ['./', './index.html', './assets/style-__V__.css', './assets/app-__V__.js'];
const PACK = __PACK__;

self.addEventListener('install', function (e) {
  self.skipWaiting();
  e.waitUntil(caches.open(V).then(function (c) {
    return Promise.all(CORE.map(function (u) { return c.add(u).catch(function () { }); }));
  }));
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k !== V; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

self.addEventListener('fetch', function (e) {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  if (u.origin !== location.origin) return;

  if (r.mode === 'navigate') {
    e.respondWith(
      fetch(r).then(function (res) {
        const cp = res.clone();
        caches.open(V).then(function (c) { c.put(r, cp); });
        return res;
      }).catch(function () {
        return caches.match(r).then(function (m) { return m || caches.match('./index.html'); });
      })
    );
    return;
  }

  e.respondWith(
    caches.match(r).then(function (m) {
      return m || fetch(r).then(function (res) {
        if (res && res.status === 200) {
          const cp = res.clone();
          caches.open(V).then(function (c) { c.put(r, cp); });
        }
        return res;
      });
    })
  );
});

/* حزمة أوفلاين: المستخدم بيطلبها بنفسه، مش بتنزل لوحدها */
self.addEventListener('message', function (e) {
  const d = e.data || {};
  const client = e.source;
  if (d.type === 'packstate') {
    e.waitUntil(caches.open(V).then(function (c) {
      return Promise.all(PACK.map(function (u) { return c.match(u); }));
    }).then(function (a) {
      var have = a.filter(Boolean).length;
      if (client) client.postMessage({ type: 'packstate', have: have, total: PACK.length });
    }));
    return;
  }
  if (d.type === 'uncache') {
    e.waitUntil(caches.open(V).then(function (c) {
      return Promise.all(PACK.map(function (u) { return c.delete(u); }));
    }).then(function () {
      if (client) client.postMessage({ type: 'uncache-done' });
    }));
    return;
  }
  if (d.type !== 'precache') return;
  const list = (d.urls && d.urls.length) ? d.urls : PACK;
  let done = 0, ok = 0;
  const tell = function () { if (client) client.postMessage({ type: 'precache-progress', done: done, total: list.length }); };
  e.waitUntil(caches.open(V).then(function (c) {
    return list.reduce(function (chain, u) {
      return chain.then(function () {
        return c.match(u).then(function (m) {
          if (m) { done++; ok++; tell(); return; }
          return fetch(u).then(function (res) {
            if (res && res.status === 200) return c.put(u, res.clone());
          }).then(function () { ok++; }).catch(function () { }).then(function () { done++; tell(); });
        });
      });
    }, Promise.resolve());
  }).then(function () {
    if (client) client.postMessage({ type: 'precache-done', ok: ok, total: list.length });
  }));
});
