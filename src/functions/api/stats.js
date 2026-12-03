// 统计读取：GET /api/stats?token=<TOKEN>&days=<N>
// Token 来自 Pages 环境变量 STATS_TOKEN（在 Cloudflare 后台设置）。
// 返回今日/累计 PV·UV、按日趋势、来源分布、热门页面,供 /admin/stats/ 面板渲染。

const CN_TZ = 8 * 3600000;

function dayKey(ts) { return new Date(ts + CN_TZ).toISOString().slice(0, 10); }

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const token = (env.STATS_TOKEN || '').trim();
  const given = (url.searchParams.get('token') || '').trim();
  if (!token) return json({ error: 'STATS_TOKEN 未配置：请在 Cloudflare Pages 的环境变量中设置' }, 503);
  if (given !== token) return json({ error: '口令不正确' }, 401);

  // 自检：先区分"绑定不存在"与"表没建"，让面板直接显示可执行的处理建议。
  if (!env.DB) {
    return json({ error: 'D1 数据库未绑定：请在 Pages 项目 Settings → Functions → D1 database bindings 添加，Variable name 填 DB，保存后必须重新部署（Deployments → Retry deployment）' }, 500);
  }

  const days = Math.min(90, Math.max(1, parseInt(url.searchParams.get('days'), 10) || 30));
  const today = dayKey(Date.now());
  const start = dayKey(Date.now() - (days - 1) * 86400000);

  try {
    const [total, todayRow, trend, sources, pages, countries] = await Promise.all([
      env.DB.prepare('SELECT COUNT(*) AS pv, COUNT(DISTINCT visitor) AS uv FROM visits').first(),
      env.DB.prepare('SELECT COUNT(*) AS pv, COUNT(DISTINCT visitor) AS uv FROM visits WHERE day=?').bind(today).first(),
      env.DB.prepare('SELECT day, COUNT(*) AS pv, COUNT(DISTINCT visitor) AS uv FROM visits WHERE day>=? GROUP BY day ORDER BY day').bind(start).all(),
      env.DB.prepare(`SELECT CASE WHEN host='' THEN '直接访问' ELSE host END AS name, COUNT(*) AS c
                      FROM visits WHERE day>=? GROUP BY host ORDER BY c DESC LIMIT 8`).bind(start).all(),
      env.DB.prepare(`SELECT path, MAX(title) AS title, COUNT(*) AS pv, COUNT(DISTINCT visitor) AS uv
                      FROM visits WHERE day>=? GROUP BY path ORDER BY pv DESC LIMIT 12`).bind(start).all(),
      env.DB.prepare(`SELECT country, COUNT(*) AS c FROM visits WHERE day>=? AND country!=''
                      GROUP BY country ORDER BY c DESC LIMIT 8`).bind(start).all(),
    ]);

    return json({
      ok: true,
      today: todayRow || { pv: 0, uv: 0 },
      total: total || { pv: 0, uv: 0 },
      days,
      trend: (trend.results || []).map(r => ({ day: r.day, pv: r.pv, uv: r.uv })),
      sources: (sources.results || []).map(r => ({ name: r.name, c: r.c })),
      pages: (pages.results || []).map(r => ({ path: r.path, title: r.title, pv: r.pv, uv: r.uv })),
      countries: (countries.results || []).map(r => ({ country: r.country, c: r.c })),
      generatedAt: new Date().toISOString(),
    });
  } catch (e) {
    const msg = e && e.message ? e.message : String(e);
    let hint = '';
    if (/no such table/i.test(msg)) {
      hint = '——visits 表不存在：请在 Cloudflare D1 数据库 → Console 执行交付包里的 schema.sql';
    } else if (/D1|binding|database/i.test(msg)) {
      hint = '——D1 绑定未生效：确认变量名精确为大写 DB，且绑定保存后已重新部署';
    }
    return json({ error: '数据库读取失败：' + msg + hint }, 500);
  }
}

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' },
  });
}
