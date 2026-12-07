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

    // 参与度维度：每条查询独立执行，单条失败不影响其余维度；错误写入 engError 便于定位。
    const engErr = [];
    const run = async (label, sql) => {
      try { return await env.DB.prepare(sql).bind(start).all(); }
      catch (e) { engErr.push(label + ': ' + (e && e.message ? e.message : String(e))); return null; }
    };
    // 用 .all() 取回，再在 JS 里聚合，避开 D1 对子查询别名 / 聚合别名的兼容差异。
    const [rowsSum, rowsDev, rowsPages, rowsVisits] = await Promise.all([
      run('eng-sum', `SELECT day, visitor, dur, scroll, nav, cta, depth, dev, path FROM engagement WHERE day>=?`),
      run('eng-dev', `SELECT dev FROM engagement WHERE day>=?`),
      run('eng-pages', `SELECT path, dur, scroll, cta FROM engagement WHERE day>=?`),
      run('visit-titles', `SELECT path, MAX(title) AS title FROM visits WHERE day>=? GROUP BY path`),
    ]);

    const E = (rowsSum && rowsSum.results) || [];
    const views = E.length;
    const avg = (f) => E.length ? Math.round(E.reduce((a, r) => a + (Number(r[f]) || 0), 0) / E.length * 10) / 10 : 0;
    const readCnt  = E.filter(r => (Number(r.scroll) || 0) >= 80).length;
    const ctaCnt   = E.filter(r => (Number(r.cta) || 0) > 0).length;
    const navCnt   = E.filter(r => (Number(r.nav) || 0) > 0).length;
    const ctaTotal = E.reduce((a, r) => a + (Number(r.cta) || 0), 0);
    const navTotal = E.reduce((a, r) => a + (Number(r.nav) || 0), 0);
    const byVisitor = {};
    E.forEach(r => { const v = r.visitor || ''; byVisitor[v] = (byVisitor[v] || 0) + 1; });
    const visitors = Object.keys(byVisitor);
    const returning = visitors.filter(v => byVisitor[v] > 1).length;

    const devMap = { '': '未知', mobile: '手机', tablet: '平板', desktop: '电脑' };
    const devCount = {};
    (((rowsDev && rowsDev.results) || []).forEach(r => {
      const k = devMap[r.dev] || '电脑'; devCount[k] = (devCount[k] || 0) + 1;
    }));
    const devices = Object.keys(devCount).map(k => ({ name: k, c: devCount[k] })).sort((a, b) => b.c - a.c);

    const titleMap = {};
    (((rowsVisits && rowsVisits.results) || []).forEach(r => { titleMap[r.path] = r.title; }));
    const pageMap = {};
    (((rowsPages && rowsPages.results) || []).forEach(r => {
      const p = r.path || '';
      if (!pageMap[p]) pageMap[p] = { path: p, views: 0, durSum: 0, scrollSum: 0, cta: 0 };
      const g = pageMap[p];
      g.views++; g.durSum += Number(r.dur) || 0; g.scrollSum += Number(r.scroll) || 0; g.cta += Number(r.cta) || 0;
    }));
    const pagesEng = Object.keys(pageMap).map(p => {
      const g = pageMap[p];
      return { path: p, title: titleMap[p] || p, views: g.views,
               avgDur: Math.round(g.durSum / g.views * 10) / 10,
               avgScroll: Math.round(g.scrollSum / g.views * 10) / 10, cta: g.cta };
    }).sort((a, b) => b.avgDur - a.avgDur).slice(0, 8);

    result.eng = {
      views,
      avgDur: avg('dur'),
      avgScroll: avg('scroll'),
      avgDepth: avg('depth'),
      readRate: pct(readCnt, views),
      ctaRate: pct(ctaCnt, views),
      navRate: pct(navCnt, views),
      returnRate: pct(returning, visitors.length),
      ctaTotal, navTotal,
      devices,
      pages: pagesEng,
    };
    if (engErr.length) result.engError = engErr;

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
