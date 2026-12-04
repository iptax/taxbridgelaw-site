// 阅读参与采集：POST /api/engage
// 只写汇总数字（停留/滚动/点击/会话深度/设备），不写点击明细或个人身份信息。
// 表结构见根目录 schema.sql 的 engagement 表。

const CN_TZ = 8 * 3600000;

function dayKey(ts) { return new Date(ts + CN_TZ).toISOString().slice(0, 10); }
function num(v, max) {
  const n = parseInt(v, 10);
  return Number.isFinite(n) ? Math.min(max, Math.max(0, n)) : 0;
}

export async function onRequestPost({ request, env }) {
  const origin = request.headers.get('Origin') || '';
  if (origin && origin !== 'https://taxbridgelaw.com' && origin !== 'http://localhost:8788') {
    return json({ ok: false, error: 'origin' }, 403);
  }

  let d;
  try { d = await request.json(); } catch { return json({ ok: false, error: 'bad json' }, 400); }
  if (!d || typeof d !== 'object') return json({ ok: false, error: 'bad body' }, 400);

  const path = String(d.path || '').slice(0, 200);
  const visitor = String(d.vid || '').slice(0, 64);
  if (!path.startsWith('/') || path.startsWith('//') || !/^[a-zA-Z0-9_-]+$/.test(visitor)) {
    return json({ ok: false, error: 'bad fields' }, 400);
  }
  if (path.startsWith('/admin/')) return json({ ok: true, skip: true });

  const row = {
    ts: Date.now(),
    path,
    visitor,
    dur: num(d.dur, 600),
    scroll: num(d.scroll, 100),
    cta: num(d.cta, 99),
    nav: num(d.nav, 99),
    depth: Math.max(1, num(d.depth, 50)),
    dev: ['mobile', 'tablet', 'desktop'].includes(d.dev) ? d.dev : '',
  };
  row.day = dayKey(row.ts);

  // 表未建好时静默跳过，不影响页面正常访问。
  try {
    await env.DB.prepare(
      `INSERT INTO engagement (ts, day, path, visitor, dur, scroll, cta, nav, depth, dev)
       VALUES (?,?,?,?,?,?,?,?,?,?)`
    ).bind(row.ts, row.day, row.path, row.visitor, row.dur, row.scroll,
           row.cta, row.nav, row.depth, row.dev).run();
  } catch (e) { /* 未执行 schema.sql 时忽略 */ }
  return json({ ok: true });
}

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' },
  });
}
