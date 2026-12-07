// 访问埋点采集：POST /api/collect
// 数据写入 Cloudflare D1（绑定名 DB），表结构见根目录 schema.sql。
// 只记录匿名统计所需字段，不采集表单内容、Cookie 或任何个人身份信息。

const DAY_MS = 86400000;
const CN_TZ = 8 * 3600000; // 北京时间 UTC+8

function dayKey(ts) {
  return new Date(ts + CN_TZ).toISOString().slice(0, 10);
}

function cleanHost(ref) {
  if (!ref) return '';
  try {
    const u = new URL(ref);
    return (u.hostname || '').replace(/^www\./, '').toLowerCase();
  } catch {
    return '';
  }
}

export async function onRequestPost({ request, env }) {
  // 只接受同源页面发起的埋点，避免被外部站点当作开放写入接口滥用。
  const origin = request.headers.get('Origin') || '';
  if (origin && origin !== 'https://taxbridgelaw.com' && origin !== 'http://localhost:8788') {
    return json({ ok: false, error: 'origin' }, 403);
  }

  let d;
  try {
    d = await request.json();
  } catch {
    return json({ ok: false, error: 'bad json' }, 400);
  }
  if (!d || typeof d !== 'object') return json({ ok: false, error: 'bad body' }, 400);

  const path = String(d.path || '').slice(0, 200);
  if (!path.startsWith('/') || path.startsWith('//')) {
    return json({ ok: false, error: 'bad path' }, 400);
  }
  // 后台与静态资源不计入统计
  if (path.startsWith('/admin/') || /\.(css|js|png|jpe?g|webp|gif|svg|ico|txt|xml)$/i.test(path)) {
    return json({ ok: true, skip: true });
  }

  const ts = Date.now();
  const visitor = String(d.vid || '').slice(0, 64);
  if (!visitor || !/^[a-zA-Z0-9_-]+$/.test(visitor)) {
    return json({ ok: false, error: 'bad visitor' }, 400);
  }

  // 同一访客同一页面 30 秒内重复刷新只记一次，避免误刷 PV。
  try {
    const recent = await env.DB.prepare(
      'SELECT 1 FROM visits WHERE visitor=? AND path=? AND ts>? LIMIT 1'
    ).bind(visitor, path, ts - 30000).first();
    if (recent) return json({ ok: true, dedup: true });
  } catch { /* 表未建好时仍继续写入尝试 */ }

  const cf = request.cf || {};
  const row = {
    ts,
    day: dayKey(ts),
    path,
    title: String(d.title || '').slice(0, 160),
    ref: String(d.ref || '').slice(0, 300),
    host: cleanHost(d.ref).slice(0, 120),
    visitor,
    width: Math.min(4000, Math.max(0, parseInt(d.w, 10) || 0)),
    lang: String(d.lang || '').slice(0, 20),
    country: String(cf.country || '').slice(0, 8),
    // 一级行政区：中国访客用于细化到省份，其他国家不用（读取端按国家显示）。
    region: String(cf.region || '').slice(0, 60),
    regionCode: String(cf.regionCode || '').slice(0, 16),
  };

  try {
    await env.DB.prepare(
      `INSERT INTO visits (ts, day, path, title, ref, host, visitor, width, lang, country, region, regionCode)
       VALUES (?,?,?,?,?,?,?,?,?,?,?,?)`
    ).bind(row.ts, row.day, row.path, row.title, row.ref, row.host,
           row.visitor, row.width, row.lang, row.country, row.region, row.regionCode).run();
  } catch (e) {
    return json({ ok: false, error: 'db' }, 500);
  }
  return json({ ok: true });
}

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' },
  });
}
