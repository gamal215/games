// دُكّان — حسابات مطورين وتقديم ألعاب ونقاط داخل المتجر.
// النقاط حبر على ورق: مفيش تحويل، مفيش شراء، مفيش سحب، ومفيش أي قيمة نقدية.

const ALLOW = "https://gamal215.github.io";
const PBKDF2_ITERS = 100000;
const SESSION_TTL = 60 * 60 * 24 * 30;      // ٣٠ يوم
const BASE_SLOTS = 3;                        // ٣ تقديمات مفتوحة في نفس الوقت
const COST_SLOT = 40;                        // فتحة تقديم إضافية
const COST_FEATURE = 60;                     // تمييز لعبة أسبوع
const SUB_POINTS = 10;                       // نقاط التقديم
const APPROVE_POINTS = 50;                   // نقاط الموافقة على لعبة
const SUBS_PER_MONTH = 3;

const json = (o, s, h) => new Response(JSON.stringify(o), {
  status: s || 200,
  headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", ...h },
});

function cors(origin) {
  const ok = origin && (origin === ALLOW || origin === ALLOW.replace("https://", "https://www."));
  return {
    "Access-Control-Allow-Origin": ok ? origin : ALLOW,
    "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type,Authorization",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin",
  };
}

const hex = (buf) => [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, "0")).join("");
const b64 = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf)));

async function hashPass(pass, saltB64) {
  const enc = new TextEncoder();
  const salt = Uint8Array.from(atob(saltB64), c => c.charCodeAt(0));
  const key = await crypto.subtle.importKey("raw", enc.encode(pass), "PBKDF2", false, ["deriveBits"]);
  const bits = await crypto.subtle.deriveBits({ name: "PBKDF2", salt, iterations: PBKDF2_ITERS, hash: "SHA-256" }, key, 256);
  return b64(bits);
}

const emailOk = (e) => /^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(e);
const clean = (s, n) => (s || "").toString().replace(/[\u0000-\u001f]/g, " ").trim().slice(0, n);

async function dev(env, id) { return await env.RATINGS.get("dev:" + id, "json"); }
async function ledger(env, id) { return (await env.RATINGS.get("ledger:" + id, "json")) || []; }

async function addPoints(env, id, delta, why) {
  const d = await dev(env, id);
  if (!d) return null;
  d.points = Math.max(0, (d.points || 0) + delta);
  const l = await ledger(env, id);
  l.unshift({ d: delta, why, at: new Date().toISOString().slice(0, 10) });
  await env.RATINGS.put("dev:" + id, JSON.stringify(d));
  await env.RATINGS.put("ledger:" + id, JSON.stringify(l.slice(0, 60)));
  return d.points;
}

async function auth(env, req) {
  const h = req.headers.get("Authorization") || "";
  const t = h.replace(/^Bearer\s+/i, "").trim();
  if (!t) return null;
  const id = await env.RATINGS.get("sess:" + t);
  if (!id) return null;
  return await dev(env, id);
}

export default {
  async fetch(req, env) {
    try { return await handle(req, env); } catch (e) { return json({ error: "exception", msg: String(e && e.message || e) }, 500, cors(req.headers.get("Origin"))); }
  },
};

async function handle(req, env) {
  {
    const url = new URL(req.url);
    const H = cors(req.headers.get("Origin"));
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: H });
    const path = url.pathname.replace(/\/+$/, "") || "/";

    // ===== حساب جديد =====
    if (path === "/register" && req.method === "POST") {
      let b; try { b = await req.json(); } catch (e) { return json({ error: "bad json" }, 400, H); }
      const name = clean(b.name, 40), email = clean(b.email, 80).toLowerCase(), pass = (b.pass || "").toString();
      if (name.length < 2) return json({ error: "name" }, 400, H);
      if (!emailOk(email)) return json({ error: "email" }, 400, H);
      if (pass.length < 8) return json({ error: "pass" }, 400, H);
      if (await env.RATINGS.get("email:" + email)) return json({ error: "taken" }, 409, H);

      const id = "d_" + hex(crypto.getRandomValues(new Uint8Array(8)));
      const salt = b64(crypto.getRandomValues(new Uint8Array(16)));
      const rec = { id, name, email, salt, hash: await hashPass(pass, salt), created: new Date().toISOString().slice(0, 10), points: 0, slots: BASE_SLOTS };
      await env.RATINGS.put("dev:" + id, JSON.stringify(rec));
      await env.RATINGS.put("email:" + email, id);
      const token = hex(crypto.getRandomValues(new Uint8Array(24)));
      await env.RATINGS.put("sess:" + token, id, { expirationTtl: SESSION_TTL });
      return json({ ok: true, token, name, points: 0, slots: BASE_SLOTS }, 200, H);
    }

    // ===== دخول =====
    if (path === "/login" && req.method === "POST") {
      let b; try { b = await req.json(); } catch (e) { return json({ error: "bad json" }, 400, H); }
      const email = clean(b.email, 80).toLowerCase(), pass = (b.pass || "").toString();
      const id = await env.RATINGS.get("email:" + email);
      if (!id) return json({ error: "bad" }, 401, H);
      const d = await dev(env, id);
      if (!d || (await hashPass(pass, d.salt)) !== d.hash) return json({ error: "bad" }, 401, H);
      const token = hex(crypto.getRandomValues(new Uint8Array(24)));
      await env.RATINGS.put("sess:" + token, id, { expirationTtl: SESSION_TTL });
      return json({ ok: true, token, name: d.name, points: d.points || 0, slots: d.slots || BASE_SLOTS }, 200, H);
    }

    // ===== حسابي =====
    if (path === "/me" && req.method === "GET") {
      const d = await auth(env, req);
      if (!d) return json({ error: "auth" }, 401, H);
      const ids = (await env.RATINGS.get("subs:" + d.id, "json")) || [];
      const subs = [];
      for (const sid of ids.slice(0, 50)) {
        const s = await env.RATINGS.get("sub:" + sid, "json");
        if (s) subs.push({ id: s.id, title: s.title, url: s.url, status: s.status, at: s.at });
      }
      const feat = await env.RATINGS.get("feat:" + d.id, "json");
      return json({
        name: d.name, email: d.email, created: d.created,
        points: d.points || 0, slots: d.slots || BASE_SLOTS,
        subs, ledger: await ledger(env, d.id), feature: feat || null,
        prices: { slot: COST_SLOT, feature: COST_FEATURE },
      }, 200, H);
    }

    // ===== تقديم لعبة =====
    if (path === "/submit" && req.method === "POST") {
      const d = await auth(env, req);
      if (!d) return json({ error: "auth" }, 401, H);
      let b; try { b = await req.json(); } catch (e) { return json({ error: "bad json" }, 400, H); }
      const title = clean(b.title, 60), link = clean(b.url, 300), desc = clean(b.desc, 600);
      if (title.length < 2) return json({ error: "title" }, 400, H);
      if (!/^https:\/\/[^\s]+$/i.test(link)) return json({ error: "url" }, 400, H);
      if (desc.length < 20) return json({ error: "desc" }, 400, H);
      if (b.rights !== true) return json({ error: "rights" }, 400, H);

      const ids = (await env.RATINGS.get("subs:" + d.id, "json")) || [];
      const open = [];
      for (const sid of ids) {
        const s = await env.RATINGS.get("sub:" + sid, "json");
        if (s && s.status === "pending") open.push(sid);
      }
      const cap = d.slots || BASE_SLOTS;
      if (open.length >= cap) return json({ error: "full", cap }, 409, H);

      const month = new Date().toISOString().slice(0, 7);
      const mk = "cnt:" + d.id + ":" + month;
      const used = parseInt((await env.RATINGS.get(mk)) || "0", 10);
      const sid = "s_" + hex(crypto.getRandomValues(new Uint8Array(6)));
      const rec = { id: sid, devId: d.id, dev: d.name, title, url: link, desc, cat: clean(b.cat, 20), status: "pending", at: new Date().toISOString().slice(0, 10) };
      await env.RATINGS.put("sub:" + sid, JSON.stringify(rec));
      ids.push(sid);
      await env.RATINGS.put("subs:" + d.id, JSON.stringify(ids.slice(-100)));
      await env.RATINGS.put("queue", JSON.stringify([sid, ...((await env.RATINGS.get("queue", "json")) || [])].slice(0, 200)));

      let pts = d.points || 0;
      if (used < SUBS_PER_MONTH) {
        await env.RATINGS.put(mk, String(used + 1), { expirationTtl: 86400 * 40 });
        pts = await addPoints(env, d.id, SUB_POINTS, "تقديم لعبة");
      }
      return json({ ok: true, id: sid, status: "pending", points: pts, note: used < SUBS_PER_MONTH ? "+" + SUB_POINTS : "0" }, 200, H);
    }

    // ===== صرف نقاط =====
    if (path === "/spend" && req.method === "POST") {
      const d = await auth(env, req);
      if (!d) return json({ error: "auth" }, 401, H);
      let b; try { b = await req.json(); } catch (e) { return json({ error: "bad json" }, 400, H); }
      const item = clean(b.item, 20);
      const cost = item === "slot" ? COST_SLOT : item === "feature" ? COST_FEATURE : 0;
      if (!cost) return json({ error: "item" }, 400, H);
      if ((d.points || 0) < cost) return json({ error: "points", need: cost, have: d.points || 0 }, 409, H);

      if (item === "slot") {
        d.slots = (d.slots || BASE_SLOTS) + 1;
        await env.RATINGS.put("dev:" + d.id, JSON.stringify(d));
      } else {
        const subId = clean(b.sub, 40);
        const s = subId ? await env.RATINGS.get("sub:" + subId, "json") : null;
        if (!s || s.devId !== d.id) return json({ error: "game" }, 400, H);
        const until = new Date(Date.now() + 7 * 86400000).toISOString().slice(0, 10);
        await env.RATINGS.put("feat:" + d.id, JSON.stringify({ title: s.title, url: s.url, by: d.name, until }));
      }
      const pts = await addPoints(env, d.id, -cost, item === "slot" ? "فتحة تقديم إضافية" : "تمييز لعبة أسبوع");
      return json({ ok: true, points: pts, slots: d.slots || BASE_SLOTS }, 200, H);
    }

    // ===== إدارة: موافقة على لعبة (مفتاح في KV) =====
    if (path === "/admin/approve" && req.method === "POST") {
      const key = req.headers.get("X-Admin-Key") || "";
      const real = await env.RATINGS.get("admin_key");
      if (!real || key !== real) return json({ error: "auth" }, 401, H);
      let b; try { b = await req.json(); } catch (e) { return json({ error: "bad json" }, 400, H); }
      const s = await env.RATINGS.get("sub:" + clean(b.id, 40), "json");
      if (!s) return json({ error: "not found" }, 404, H);
      s.status = clean(b.status, 12) === "rejected" ? "rejected" : "approved";
      s.reason = clean(b.reason, 200);
      await env.RATINGS.put("sub:" + s.id, JSON.stringify(s));
      if (s.status === "approved") await addPoints(env, s.devId, APPROVE_POINTS, "الموافقة على لعبة");
      return json({ ok: true, status: s.status }, 200, H);
    }


    // ===== المنشور للعامة =====
    if (path === "/published" && req.method === "GET") {
      const ids = (await env.RATINGS.get("queue", "json")) || [];
      const out = [];
      for (const sid of ids.slice(0, 100)) {
        const s = await env.RATINGS.get("sub:" + sid, "json");
        if (s && s.status === "approved") out.push({ title: s.title, url: s.url, desc: s.desc, cat: s.cat, dev: s.dev, at: s.at });
      }
      return json({ games: out }, 200, H);
    }

    // ===== الطابور للمراجعة =====
    if (path === "/admin/queue" && req.method === "GET") {
      const key = req.headers.get("X-Admin-Key") || "";
      const real = await env.RATINGS.get("admin_key");
      if (!real || key !== real) return json({ error: "auth" }, 401, H);
      const ids = (await env.RATINGS.get("queue", "json")) || [];
      const pending = [], done = [];
      for (const sid of ids.slice(0, 200)) {
        const s = await env.RATINGS.get("sub:" + sid, "json");
        if (!s) continue;
        const item = { id: s.id, title: s.title, url: s.url, desc: s.desc, cat: s.cat, dev: s.dev, at: s.at, status: s.status, reason: s.reason || "" };
        (s.status === "pending" ? pending : done).push(item);
      }
      return json({ pending, done: done.slice(0, 30) }, 200, H);
    }

    // ===== مميزات المتجر (قراءة عامة) =====
    if (path === "/featured" && req.method === "GET") {
      const out = [];
      const list = await env.RATINGS.list({ prefix: "feat:", limit: 50 });
      for (const k of list.keys) {
        const f = await env.RATINGS.get(k.name, "json");
        if (f && f.until >= new Date().toISOString().slice(0, 10)) out.push(f);
      }
      return json({ featured: out }, 200, H);
    }

    return json({ error: "not found" }, 404, H);
  }
}
