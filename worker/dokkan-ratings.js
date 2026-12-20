// دُكّان — تقييمات حقيقية على Cloudflare Worker + KV
// مفيش توكن GitHub، مفيش سر في الفرونت إند. التخزين كله في KV.

const ALLOW = "https://gamal215.github.io";
const GAMES = new Set();           // بتتعبّى من قائمة في KV (اختياري) أو بتتخطّى
const MAX_TEXT = 600;
const MIN_GAP = 20;                // ثانية بين تقييمين من نفس البصمة
const MAX_PER_HOUR = 30;           // أقصى تقييمات من نفس IP في الساعة

function cors(origin) {
  const ok = origin && (origin === ALLOW || origin === ALLOW.replace("https://", "https://www."));
  return {
    "Access-Control-Allow-Origin": ok ? origin : ALLOW,
    "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin",
  };
}
const json = (obj, status, h) =>
  new Response(JSON.stringify(obj), { status: status || 200, headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "public, max-age=30", ...h } });

function weekKey(d) {
  const t = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()));
  const day = (t.getUTCDay() + 6) % 7;
  t.setUTCDate(t.getUTCDate() - day + 3);
  const firstThu = new Date(Date.UTC(t.getUTCFullYear(), 0, 4));
  const fday = (firstThu.getUTCDay() + 6) % 7;
  firstThu.setUTCDate(firstThu.getUTCDate() - fday + 3);
  const n = 1 + Math.round((t - firstThu) / (7 * 86400000));
  return t.getUTCFullYear() + "-W" + String(n).padStart(2, "0");
}

async function sha(s) {
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return [...new Uint8Array(d)].slice(0, 12).map(b => b.toString(16).padStart(2, "0")).join("");
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const H = cors(req.headers.get("Origin"));
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: H });

    const slug = (url.searchParams.get("game") || "").toLowerCase().replace(/[^a-z0-9-]/g, "").slice(0, 40);


    // ===== عدّاد اللعب =====
    if (url.pathname === "/play" && req.method === "POST") {
      let b; try { b = await req.json(); } catch (e) { return json({error:"bad json"},400,H); }
      const g = (b.game || "").toLowerCase().replace(/[^a-z0-9-]/g, "").slice(0, 40);
      if (!g) return json({ error: "game required" }, 400, H);
      const ip = req.headers.get("CF-Connecting-IP") || "0.0.0.0";
      const fp = await sha(ip + "|" + (req.headers.get("User-Agent") || "").slice(0, 120));
      const now = Date.now();
      const day = Math.floor(now / 86400000);
      const seenKey = "seen:" + g + ":" + fp;
      const seen = await env.RATINGS.get(seenKey);
      const plays = parseInt((await env.RATINGS.get("plays:" + g)) || "0", 10) + 1;
      await env.RATINGS.put("plays:" + g, String(plays));
      if (!seen) {
        const uniq = parseInt((await env.RATINGS.get("uniq:" + g)) || "0", 10) + 1;
        await env.RATINGS.put("uniq:" + g, String(uniq));
        await env.RATINGS.put(seenKey, "1", { expirationTtl: 2592000 });
      } else {
        const ret = parseInt((await env.RATINGS.get("ret:" + g)) || "0", 10) + 1;
        await env.RATINGS.put("ret:" + g, String(ret));
      }
      const dk = "day:" + g + ":" + day;
      const dc = parseInt((await env.RATINGS.get(dk)) || "0", 10) + 1;
      await env.RATINGS.put(dk, String(dc), { expirationTtl: 86400 * 40 });
      return json({ ok: true, plays, returning: !!seen }, 200, H);
    }

    if (url.pathname === "/stats") {
      const g = slug;
      if (!g) return json({ error: "game required" }, 400, H);
      const plays = parseInt((await env.RATINGS.get("plays:" + g)) || "0", 10);
      const uniq = parseInt((await env.RATINGS.get("uniq:" + g)) || "0", 10);
      const ret = parseInt((await env.RATINGS.get("ret:" + g)) || "0", 10);
      return json({ game: g, plays, players: uniq, returns: ret,
                    returnRate: uniq ? Math.round((ret / uniq) * 100) : 0 }, 200, H);
    }

    // ===== حائط الشرف: أعلى نتيجة لكل لعبة، بتتصفّر كل أسبوع =====
    if (url.pathname === "/wall" && req.method === "GET") {
      const wk = weekKey(new Date());
      const list = await env.RATINGS.list({ prefix: "wall:" + wk + ":", limit: 200 });
      const games = {};
      for (const k of list.keys) {
        const g = k.name.slice(("wall:" + wk + ":").length);
        const top = await env.RATINGS.get(k.name, "json");
        if (top && top.length) games[g] = { best: top[0], n: top.length };
      }
      return json({ week: wk, games }, 200, H);
    }

    if (url.pathname === "/score" && req.method === "POST") {
      let b; try { b = await req.json(); } catch (e) { return json({ error: "bad json" }, 400, H); }
      const g = (b.game || "").toLowerCase().replace(/[^a-z0-9-]/g, "").slice(0, 40);
      const sc = parseInt(b.score, 10);
      if (!g || !(sc >= 0 && sc <= 1000000)) return json({ error: "game and score 0-1000000" }, 400, H);
      const ip = req.headers.get("CF-Connecting-IP") || "0.0.0.0";
      const fp = await sha(ip + "|" + (req.headers.get("User-Agent") || "").slice(0, 120));
      const now = Date.now();
      const lastAt = parseInt((await env.RATINGS.get("sc:" + fp)) || "0", 10);
      if (lastAt && now - lastAt < 3000) return json({ error: "too fast" }, 429, H);
      await env.RATINGS.put("sc:" + fp, String(now), { expirationTtl: 600 });
      const wk = weekKey(new Date());
      const key = "wall:" + wk + ":" + g;
      const top = (await env.RATINGS.get(key, "json")) || [];
      top.push(sc);
      top.sort((a, b) => b - a);
      const trimmed = top.slice(0, 10);
      await env.RATINGS.put(key, JSON.stringify(trimmed), { expirationTtl: 86400 * 21 });
      const rank = trimmed.indexOf(sc) + 1;
      return json({ ok: true, week: wk, best: trimmed[0], rank: rank || null }, 200, H);
    }

    // قراءة التقييمات
    if (req.method === "GET") {
      if (!slug) return json({ error: "game required" }, 400, H);
      const agg = (await env.RATINGS.get("agg:" + slug, "json")) || { count: 0, sum: 0 };
      const last = (await env.RATINGS.get("last:" + slug, "json")) || [];
      return json({
        game: slug,
        count: agg.count,
        avg: agg.count ? Math.round((agg.sum / agg.count) * 10) / 10 : 0,
        reviews: last.slice(0, 10),
      }, 200, H);
    }

    if (req.method !== "POST") return json({ error: "method" }, 405, H);

    // كتابة تقييم
    let body;
    try { body = await req.json(); } catch (e) { return json({ error: "bad json" }, 400, H); }
    const stars = parseInt(body.stars, 10);
    if (!slug || !(stars >= 1 && stars <= 5)) return json({ error: "stars 1-5" }, 400, H);
    const text = (body.text || "").toString().slice(0, MAX_TEXT).replace(/[\u0000-\u001f]/g, " ").trim();

    const ip = req.headers.get("CF-Connecting-IP") || "0.0.0.0";
    const ua = (req.headers.get("User-Agent") || "").slice(0, 120);
    const fp = await sha(ip + "|" + ua);

    // حد أدنى بين التقييمين
    const lastAt = parseInt((await env.RATINGS.get("fp:" + fp)) || "0", 10);
    const now = Date.now();
    if (lastAt && now - lastAt < MIN_GAP * 1000) return json({ error: "too fast", retry: MIN_GAP }, 429, H);

    // حد أقصى في الساعة
    const hourKey = "hr:" + ip + ":" + Math.floor(now / 3600000);
    const n = parseInt((await env.RATINGS.get(hourKey)) || "0", 10);
    if (n >= MAX_PER_HOUR) return json({ error: "too many" }, 429, H);

    const agg = (await env.RATINGS.get("agg:" + slug, "json")) || { count: 0, sum: 0 };
    agg.count += 1; agg.sum += stars;
    const last = (await env.RATINGS.get("last:" + slug, "json")) || [];
    last.unshift({ stars, text, at: new Date(now).toISOString().slice(0, 10), dev: fp.slice(0, 6) });
    while (last.length > 30) last.pop();

    await env.RATINGS.put("agg:" + slug, JSON.stringify(agg));
    await env.RATINGS.put("last:" + slug, JSON.stringify(last));
    await env.RATINGS.put("fp:" + fp, String(now), { expirationTtl: 86400 });
    await env.RATINGS.put(hourKey, String(n + 1), { expirationTtl: 3600 });

    return json({ ok: true, count: agg.count, avg: Math.round((agg.sum / agg.count) * 10) / 10 }, 200, H);
  },
};
