// 部署自检：GET /api/diag?token=<TOKEN>
// 一次返回口令、D1 绑定、数据表三项状态，便于定位统计面板报错。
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
    out.checks.table = { pass: false, note: '跳过：D1 绑定不存在' };
    out.next = '先修复 D1 绑定，保存后在 Deployments 点 Retry deployment 重新部署，再访问本地址复查。';
    return json(out);
  }
  out.checks.d1_binding = { pass: true, note: 'env.DB 绑定存在' };

  // 3) 数据表
  try {
    const t = await env.DB.prepare("SELECT name FROM sqlite_master WHERE type='table' AND name='visits'").first();
    if (!t) {
      out.checks.table = {
        pass: false,
        note: 'visits 表不存在：在 Cloudflare D1 数据库 → Console 粘贴执行交付包里的 schema.sql',
      };
      out.next = '执行 schema.sql 后无需重新部署，直接刷新本地址复查。';
      return json(out);
    }
    out.checks.table = { pass: true, note: 'visits 表存在' };
    try {
      const c = await env.DB.prepare('SELECT COUNT(*) AS n FROM visits').first();
      out.checks.rows = { pass: true, note: '当前记录数 ' + (c && c.n != null ? c.n : 0) };
    } catch (e) {
      out.checks.rows = { pass: false, note: '读取记录数失败：' + (e && e.message ? e.message : String(e)) };
    }
    out.next = '三项均正常。若面板仍报错，请确认面板所在页面与 /api/stats 是同一次部署（无痕窗口重试），并确认 Functions 已生效。';
  } catch (e) {
    out.checks.table = {
      pass: false,
      note: '查询数据表失败：' + (e && e.message ? e.message : String(e)),
    };
    out.next = '多为 D1 绑定未生效，请在 Deployments 点 Retry deployment 后复查。';
  }
  return json(out);
}
