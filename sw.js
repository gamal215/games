/* دُكّان — أوفلاين خفيف. HTML دايماً من الشبكة الأول، والأصول المتفرّقة من الكاش. */
const V = 'dokkan-d85cce';
const CORE = ['./', './index.html', './assets/style-d85cce.css', './assets/app-d85cce.js'];
const PACK = ["./index.html", "./g/birka.html", "./g/bla-leil.html", "./g/blad-alsirab.html", "./g/dusk-slice.html", "./g/fish.html", "./g/ghabash.html", "./g/hares-almasalla.html", "./g/hisn-al-raml.html", "./g/hitta.html", "./g/ink-range.html", "./g/khenaqa.html", "./g/mada.html", "./g/maktabati.html", "./g/masarat.html", "./g/meen-yaaref.html", "./g/myth.html", "./g/neon-rain.html", "./g/nizal.html", "./g/ruqa.html", "./g/sakura-sky.html", "./g/souq.html", "./g/suhail.html", "./g/tarab.html", "./g/thonis.html", "./g/zill.html", "./covers-97be53/birka.webp", "./covers-97be53/bla-leil.webp", "./covers-97be53/blad-alsirab.webp", "./covers-97be53/dusk-slice.webp", "./covers-97be53/fish.webp", "./covers-97be53/ghabash.webp", "./covers-97be53/hares-almasalla.webp", "./covers-97be53/hisn-al-raml.webp", "./covers-97be53/hitta.webp", "./covers-97be53/ink-range.webp", "./covers-97be53/khenaqa.webp", "./covers-97be53/mada.webp", "./covers-97be53/maktabati.webp", "./covers-97be53/masarat.webp", "./covers-97be53/meen-yaaref.webp", "./covers-97be53/myth.webp", "./covers-97be53/neon-rain.webp", "./covers-97be53/nizal.webp", "./covers-97be53/ruqa.webp", "./covers-97be53/sakura-sky.webp", "./covers-97be53/souq.webp", "./covers-97be53/suhail.webp", "./covers-97be53/tarab.webp", "./covers-97be53/thonis.webp", "./covers-97be53/zill.webp", "./shots/birka-1.webp", "./shots/bla-leil-1.webp", "./shots/dusk-slice-1.webp", "./shots/fish-1.webp", "./shots/ghabash-1.webp", "./shots/hares-almasalla-1.webp", "./shots/hisn-al-raml-1.webp", "./shots/hitta-1.webp", "./shots/ink-range-1.webp", "./shots/khenaqa-1.webp", "./shots/mada-1.webp", "./shots/maktabati-1.webp", "./shots/masarat-1.webp", "./shots/myth-1.webp", "./shots/neon-rain-1.webp", "./shots/nizal-1.webp", "./shots/ruqa-1.webp", "./shots/sakura-sky-1.webp", "./shots/souq-1.webp", "./shots/suhail-1.webp", "./shots/tarab-1.webp", "./shots/thonis-1.webp", "./shots/zill-1.webp", "./ruqa.html", "./maktabati.html"];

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
