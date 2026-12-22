// 预约咨询记录读取/删除：
//   GET    /api/contacts?token=<TOKEN>&limit=<N>   （也支持 X-Admin-Token 请求头）
//   DELETE /api/contacts  header X-Admin-Token: <TOKEN>, body {"ids":[1,2,3]} 或 {"id":1}
// 复用统计口令 STATS_TOKEN，避免新增配置。仅返回最近 N 条（默认 100，上限 500）。
// 前端后台页面：/admin/contacts/

const ALLOWED_HOSTS = ['taxbridgelaw.com', 'localhost', '127.0.0.1'];

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
    },
  });
}

function sameOrigin(request) {
  const origin = request.headers.get('Origin') || '';
  if (!origin) return true;
  try {
    const host = new URL(origin).hostname.replace(/^www\./, '').toLowerCase();
    return !host || ALLOWED_HOSTS.indexOf(host) !== -1;
  } catch {
    return false;
  }
}

function auth(request, env) {
  const token = (env.STATS_TOKEN || '').trim();
  if (!token) return { error: json({ error: 'STATS_TOKEN 未配置：请在 Cloudflare Pages 环境变量中设置' }, 503) };
  const given = ((request.headers.get('X-Admin-Token') || '')
    || (request.method === 'GET' ? (new URL(request.url).searchParams.get('token') || '') : '')).trim();
  if (given !== token) return { error: json({ error: '口令不正确' }, 401) };
  if (!sameOrigin(request)) return { error: json({ error: '非本站来源' }, 403) };
  if (!env.DB) return { error: json({ error: 'D1 未绑定：变量名需为 DB' }, 503) };
  return {};
}

export async function onRequestGet({ request, env }) {
  const denied = auth(request, env);
  if (denied.error) return denied.error;

  const limit = Math.min(500, Math.max(1, parseInt(new URL(request.url).searchParams.get('limit'), 10) || 100));
  let rows;
  try {
    const res = await env.DB.prepare(
      'SELECT id, ts, day, name, phone, stage, issue, wechat, email, role, lang FROM contacts ORDER BY ts DESC LIMIT ?'
    ).bind(limit).all();
    rows = res && res.results ? res.results : [];
  } catch (e) {
    return json({ error: '读取失败（是否已在 D1 执行 schema.sql 建立 contacts 表？）', detail: String(e && e.message || e) }, 500);
  }
  return json({ ok: true, count: rows.length, items: rows });
}

export async function onRequestDelete({ request, env }) {
  const denied = auth(request, env);
  if (denied.error) return denied.error;

  const ct = request.headers.get('Content-Type') || '';
  if (ct.indexOf('application/json') === -1) return json({ error: '需以 JSON 提交' }, 400);

  let d;
  try { d = await request.json(); } catch { return json({ error: '请求体格式错误' }, 400); }
  const raw = Array.isArray(d && d.ids) ? d.ids : (d && d.id != null ? [d.id] : []);
  const ids = Array.from(new Set(raw.map(Number).filter(n => Number.isInteger(n) && n > 0)));
  if (!ids.length) return json({ error: '缺少有效的记录 ID' }, 400);
  if (ids.length > 100) return json({ error: '单次最多删除 100 条' }, 400);

  const placeholders = ids.map(() => '?').join(',');
  try {
    const res = await env.DB.prepare(`DELETE FROM contacts WHERE id IN (${placeholders})`).bind(...ids).run();
    const deleted = res && res.meta && typeof res.meta.changes === 'number' ? res.meta.changes : ids.length;
    return json({ ok: true, deleted });
  } catch (e) {
    return json({ error: '删除失败', detail: String(e && e.message || e) }, 500);
  }
}
