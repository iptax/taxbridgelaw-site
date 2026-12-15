// 预约咨询记录读取：GET /api/contacts?token=<TOKEN>&limit=<N>
// 复用统计口令 STATS_TOKEN，避免新增配置。仅返回最近 N 条（默认 100，上限 500）。
// 前端后台页面：/admin/contacts/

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

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const token = (env.STATS_TOKEN || '').trim();
  const given = (url.searchParams.get('token') || '').trim();
  if (!token) return json({ error: 'STATS_TOKEN 未配置：请在 Cloudflare Pages 环境变量中设置' }, 503);
  if (given !== token) return json({ error: '口令不正确' }, 401);
  if (!env.DB) return json({ error: 'D1 未绑定：变量名需为 DB' }, 503);

  const limit = Math.min(500, Math.max(1, parseInt(url.searchParams.get('limit'), 10) || 100));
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
