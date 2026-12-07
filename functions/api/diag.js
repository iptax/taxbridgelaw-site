// 部署自检：GET /api/diag?token=<TOKEN>
// 检查口令、D1 绑定、visits 表、engagement 表四项状态，定位统计面板"新维度无数据"。
// 仅凭 STATS_TOKEN 访问，不泄露任何访问数据。

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj, null, 2), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' },
  });
}

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const token = (env.STATS_TOKEN || '').trim();
  const given = (url.searchParams.get('token') || '').trim();
  if (!token) return json({ ok: false, error: 'STATS_TOKEN 未配置（Production 环境变量）' }, 503);
  if (given !== token) return json({ ok: false, error: '口令不正确' }, 401);

  const out = {
    ok: true,
    checks: {},
    environment: 'production-env-read',
  };

  // 1) 口令
  out.checks.token = { pass: true, note: 'STATS_TOKEN 已配置且口令正确' };

  // 2) D1 绑定
  if (!env.DB) {
    out.checks.d1_binding = {
      pass: false,
      note: 'D1 未绑定或变量名不对：Pages → Settings → Functions → D1 database bindings，Variable name 必须精确为大写 DB',
    };
    out.next = '先修复 D1 绑定，保存后在 Deployments 点 Retry deployment 重新部署，再访问本地址复查。';
    return json(out);
  }
  out.checks.d1_binding = { pass: true, note: 'env.DB 绑定存在' };

  // 3) visits 表
  let visitsOk = false;
  try {
    const t = await env.DB.prepare("SELECT name FROM sqlite_master WHERE type='table' AND name='visits'").first();
    if (!t) {
      out.checks.visits_table = {
        pass: false,
        note: 'visits 表不存在：在 Cloudflare D1 控制台执行交付包里的 schema.sql',
      };
    } else {
      visitsOk = true;
      out.checks.visits_table = { pass: true, note: 'visits 表存在' };
      try {
        const c = await env.DB.prepare('SELECT COUNT(*) AS n FROM visits').first();
        out.checks.visits_rows = { pass: true, note: '当前记录数 ' + (c && c.n != null ? c.n : 0) };
      } catch (e) {
        out.checks.visits_rows = { pass: false, note: '读取记录数失败：' + (e && e.message ? e.message : String(e)) };
      }
    }
  } catch (e) {
    out.checks.visits_table = {
      pass: false,
      note: '查询数据表失败：' + (e && e.message ? e.message : String(e)),
    };
  }

  // 4) engagement 表（V29 新增维度依赖）
  try {
    const t = await env.DB.prepare("SELECT name FROM sqlite_master WHERE type='table' AND name='engagement'").first();
    if (!t) {
      out.checks.engagement_table = {
        pass: false,
        note: 'engagement 表不存在 —— 这就是新维度无数据的原因。注意：你执行 SQL 的 D1 库可能不是 Pages 绑定的那个库。',
      };
    } else {
      out.checks.engagement_table = { pass: true, note: 'engagement 表存在' };
      try {
        const c = await env.DB.prepare('SELECT COUNT(*) AS n FROM engagement').first();
        out.checks.engagement_rows = {
          pass: true,
          note: '当前记录数 ' + (c && c.n != null ? c.n : 0) + ((c && c.n) ? '（数据已上报，刷新统计面板即可看到新维度）' : '（表存在但尚无数据：访客浏览页面并离开后才会上报，等几分钟再刷新）'),
        };
      } catch (e) {
        out.checks.engagement_rows = { pass: false, note: '读取失败：' + (e && e.message ? e.message : String(e)) };
      }
    }
  } catch (e) {
    out.checks.engagement_table = {
      pass: false,
      note: '查询 engagement 表失败：' + (e && e.message ? e.message : String(e)),
    };
  }

  // 结论
  const eng = out.checks.engagement_table;
  if (!visitsOk) {
    out.next = 'visits 表都不存在，请确认在正确的 D1 库执行 schema.sql，然后刷新本地址复查。';
  } else if (eng && eng.pass) {
    out.next = '两表均正常。新维度若仍无数据，多为上报延迟：访客浏览页面并离开后才会上报，等几分钟刷新统计面板。';
  } else {
    out.next = 'engagement 表缺失：请到 Cloudflare → Workers & Pages → 你的 Pages 项目 → Settings → Functions → D1 database bindings，确认绑定的是 database_id = c2a74842-f4f4-4d05-b96e-da74fe22a771 的库；再到 D1 → 该库 → Console 执行 schema.sql。执行后无需重新部署，刷新本地址复查。';
  }
  return json(out);
}
