// 统计读取：GET /api/stats?token=<TOKEN>&days=<N>
// Token 来自 Pages 环境变量 STATS_TOKEN（在 Cloudflare 后台设置）。
// 返回：PV·UV、趋势、来源（域名+分类）、地区、设备/语言画像、阅读参与度、内容表现榜。
// engagement 表未建时自动降级：只返回原有维度，不影响旧面板功能。

const CN_TZ = 8 * 3600000;
function dayKey(ts) { return new Date(ts + CN_TZ).toISOString().slice(0, 10); }
function pct(part, total) { return total ? Math.round(part / total * 1000) / 10 : 0; }

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const token = (env.STATS_TOKEN || '').trim();
  const given = (url.searchParams.get('token') || '').trim();
  if (!token) return json({ error: 'STATS_TOKEN 未配置：请在 Cloudflare Pages 的环境变量中设置' }, 503);
  if (given !== token) return json({ error: '口令不正确' }, 401);
  if (!env.DB) {
    return json({ error: 'D1 数据库未绑定：请在 Pages 项目 Settings → Functions → D1 database bindings 添加，Variable name 填 DB，保存后必须重新部署（Deployments → Retry deployment）' }, 500);
  }

  const days = Math.min(90, Math.max(1, parseInt(url.searchParams.get('days'), 10) || 30));
  const today = dayKey(Date.now());
  const start = dayKey(Date.now() - (days - 1) * 86400000);

  try {
    const [total, todayRow, trend, sources, pages, countries, sourceGroups, langs] = await Promise.all([
      env.DB.prepare('SELECT COUNT(*) AS pv, COUNT(DISTINCT visitor) AS uv FROM visits').first(),
      env.DB.prepare('SELECT COUNT(*) AS pv, COUNT(DISTINCT visitor) AS uv FROM visits WHERE day=?').bind(today).first(),
      env.DB.prepare('SELECT day, COUNT(*) AS pv, COUNT(DISTINCT visitor) AS uv FROM visits WHERE day>=? GROUP BY day ORDER BY day').bind(start).all(),
      env.DB.prepare(`SELECT CASE WHEN host='' THEN '直接访问' ELSE host END AS name, COUNT(*) AS c
                      FROM visits WHERE day>=? GROUP BY host ORDER BY c DESC LIMIT 8`).bind(start).all(),
      env.DB.prepare(`SELECT path, MAX(title) AS title, COUNT(*) AS pv, COUNT(DISTINCT visitor) AS uv
                      FROM visits WHERE day>=? GROUP BY path ORDER BY pv DESC LIMIT 12`).bind(start).all(),
      env.DB.prepare(`SELECT country, COUNT(*) AS c FROM visits WHERE day>=? AND country!=''
                      GROUP BY country ORDER BY c DESC LIMIT 8`).bind(start).all(),
      env.DB.prepare(`SELECT name, COUNT(*) AS c FROM (
                        SELECT CASE
                          WHEN host='' THEN '直接访问'
                          WHEN host LIKE '%baidu%' OR host LIKE '%google%' OR host LIKE '%bing%'
                            OR host LIKE '%sogou%' OR host LIKE '%so.com%' OR host LIKE '%360%'
                            OR host LIKE '%yahoo%' THEN '搜索引擎'
                          WHEN host LIKE '%weixin%' OR host LIKE '%wechat%' OR host LIKE '%weibo%'
                            OR host LIKE '%xiaohongshu%' OR host LIKE '%zhihu%' OR host LIKE '%douyin%'
                            OR host LIKE '%qq.com%' THEN '社交媒体'
                          ELSE '外部链接' END AS name
                        FROM visits WHERE day>=?
                      ) GROUP BY name ORDER BY c DESC`).bind(start).all(),
      env.DB.prepare(`SELECT CASE WHEN lang LIKE 'zh%' THEN '中文' WHEN lang LIKE 'en%' THEN 'English'
                        ELSE '其他' END AS name, COUNT(*) AS c
                      FROM visits WHERE day>=? GROUP BY name ORDER BY c DESC`).bind(start).all(),
    ]);

    const result = {
      ok: true,
      today: todayRow || { pv: 0, uv: 0 },
      total: total || { pv: 0, uv: 0 },
      days,
      trend: (trend.results || []).map(r => ({ day: r.day, pv: r.pv, uv: r.uv })),
      sources: (sources.results || []).map(r => ({ name: r.name, c: r.c })),
      sourceGroups: (sourceGroups.results || []).map(r => ({ name: r.name, c: r.c })),
      langs: (langs.results || []).map(r => ({ name: r.name, c: r.c })),
      pages: (pages.results || []).map(r => ({ path: r.path, title: r.title, pv: r.pv, uv: r.uv })),
      countries: (countries.results || []).map(r => ({ country: r.country, c: r.c })),
      eng: null,
      generatedAt: new Date().toISOString(),
    };

    // 参与度维度依赖新增的 engagement 表；表不存在时静默降级。
    try {
      const [sum, ret, devices, engagedPages] = await Promise.all([
        env.DB.prepare(`SELECT COUNT(*) AS views,
                          ROUND(AVG(dur),1) AS avgDur, ROUND(AVG(scroll),1) AS avgScroll,
                          ROUND(AVG(depth),1) AS avgDepth,
                          SUM(CASE WHEN scroll>=80 THEN 1 ELSE 0 END) AS readCnt,
                          SUM(CASE WHEN cta>0 THEN 1 ELSE 0 END) AS ctaCnt,
                          SUM(CASE WHEN nav>0 THEN 1 ELSE 0 END) AS navCnt,
                          SUM(cta) AS ctaTotal, SUM(nav) AS navTotal
                        FROM engagement WHERE day>=?`).bind(start).first(),
        env.DB.prepare(`SELECT COUNT(*) AS total, SUM(CASE WHEN c>1 THEN 1 ELSE 0 END) AS returning
                        FROM (SELECT visitor, COUNT(*) AS c FROM engagement WHERE day>=? GROUP BY visitor)`).bind(start).first(),
        env.DB.prepare(`SELECT CASE WHEN dev='' THEN '未知' WHEN dev='mobile' THEN '手机'
                          WHEN dev='tablet' THEN '平板' ELSE '电脑' END AS name, COUNT(*) AS c
                        FROM engagement WHERE day>=? GROUP BY dev ORDER BY c DESC`).bind(start).all(),
        env.DB.prepare(`SELECT e.path, MAX(v.title) AS title, COUNT(*) AS views,
                          ROUND(AVG(e.dur),1) AS avgDur, ROUND(AVG(e.scroll),1) AS avgScroll,
                          SUM(e.cta) AS cta
                        FROM engagement e LEFT JOIN visits v ON v.path=e.path
                        WHERE e.day>=? GROUP BY e.path ORDER BY avgDur DESC LIMIT 8`).bind(start).all(),
      ]);
      const s = sum || {};
      const views = s.views || 0;
      result.eng = {
        views,
        avgDur: s.avgDur || 0,
        avgScroll: s.avgScroll || 0,
        avgDepth: s.avgDepth || 0,
        readRate: pct(s.readCnt || 0, views),
        ctaRate: pct(s.ctaCnt || 0, views),
        navRate: pct(s.navCnt || 0, views),
        returnRate: pct((ret && ret.returning) || 0, (ret && ret.total) || 0),
        ctaTotal: s.ctaTotal || 0,
        navTotal: s.navTotal || 0,
        devices: (devices.results || []).map(r => ({ name: r.name, c: r.c })),
        pages: (engagedPages.results || []).map(r => ({
          path: r.path, title: r.title || r.path, views: r.views,
          avgDur: r.avgDur, avgScroll: r.avgScroll, cta: r.cta,
        })),
      };
    } catch (e) { /* engagement 表尚未创建，保持 result.eng = null */ }

    return json(result);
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
