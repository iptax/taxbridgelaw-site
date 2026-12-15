// 预约咨询表单接收：POST /api/contact
// 同源接口，数据写入 Cloudflare D1（绑定名 DB），不再依赖境外第三方表单服务。
// 表结构见根目录 schema.sql 的 contacts 表。
// 可选通知：如设置环境变量 CONTACT_WEBHOOK，会向其 POST 一条 JSON 通知
// （可填企业微信/钉钉/飞书机器人或自建邮件网关地址）；未设置不影响提交成功。

const DAY_MS = 86400000;
const CN_TZ = 8 * 3600000;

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

function clean(v, max) {
  return String(v == null ? '' : v).trim().slice(0, max);
}

function validPhone(p) {
  // 中国大陆手机号 / 固话 / 含 +、空格、连字符的国际号码
  return /^[0-9+\s()-]{6,25}$/.test(p);
}

function dayKey(ts) {
  return new Date(ts + CN_TZ).toISOString().slice(0, 10);
}

export async function onRequestPost({ request, env }) {
  // 只接受同源提交，避免被外部站点当作开放写入接口滥用
  const origin = request.headers.get('Origin') || '';
  if (origin) {
    let host = '';
    try { host = new URL(origin).hostname.replace(/^www\./, '').toLowerCase(); } catch { /* ignore */ }
    const allowed = ['taxbridgelaw.com', 'localhost', '127.0.0.1'];
    if (host && allowed.indexOf(host) === -1) return json({ ok: false, error: 'origin' }, 403);
  }

  let d;
  const ct = request.headers.get('Content-Type') || '';
  try {
    d = ct.indexOf('application/json') !== -1
      ? await request.json()
      : Object.fromEntries(await request.formData());
  } catch {
    return json({ ok: false, error: 'bad body' }, 400);
  }
  if (!d || typeof d !== 'object') return json({ ok: false, error: 'bad body' }, 400);

  //  honeypot：真人看不到该字段，机器人填满即丢弃（对用户显示为成功，避免泄露判断逻辑）
  if (clean(d.website, 200) || clean(d.company_website, 200)) {
    return json({ ok: true, skip: true });
  }

  const phone = clean(d.phone, 40);
  const issue = clean(d.issue, 4000);
  const consent = clean(d.consent, 10);

  if (!validPhone(phone)) return json({ ok: false, error: 'phone' }, 400);
  if (issue.length < 4) return json({ ok: false, error: 'issue' }, 400);
  if (consent !== 'yes' && consent !== 'true' && consent !== 'on' && consent !== '1') {
    return json({ ok: false, error: 'consent' }, 400);
  }

  const row = {
    ts: Date.now(),
    name: clean(d.name, 80),
    phone,
    stage: clean(d.stage, 120),
    issue,
    wechat: clean(d.wechat, 80),
    email: clean(d.email, 160),
    role: clean(d.role, 80),
    consent: 1,
    lang: clean(d.lang, 10) || 'zh',
    ua: (request.headers.get('User-Agent') || '').slice(0, 300),
  };
  row.day = dayKey(row.ts);

  // 同一手机号 60 秒内重复提交只记一次，防止误触/刷屏
  if (env.DB) {
    try {
      const recent = await env.DB.prepare(
        'SELECT 1 FROM contacts WHERE phone=? AND ts>? LIMIT 1'
      ).bind(row.phone, row.ts - 60000).first();
      if (recent) return json({ ok: true, dedup: true });
    } catch { /* 表未建好时继续尝试写入，由下方错误分支给出明确提示 */ }
  }

  if (!env.DB) {
    return json({ ok: false, error: 'db_binding', message: 'D1 未绑定（变量名需为 DB）' }, 503);
  }

  try {
    await env.DB.prepare(
      `INSERT INTO contacts (ts, day, name, phone, stage, issue, wechat, email, role, consent, lang, ua)
       VALUES (?,?,?,?,?,?,?,?,?,?,?,?)`
    ).bind(row.ts, row.day, row.name, row.phone, row.stage, row.issue,
           row.wechat, row.email, row.role, 'yes', row.lang, row.ua).run();
  } catch (e) {
    return json({ ok: false, error: 'db', detail: String(e && e.message || e) }, 500);
  }

  // 可选通知：失败不影响提交结果，前端仍显示成功
  const hook = (env.CONTACT_WEBHOOK || '').trim();
  if (hook && /^https:\/\//i.test(hook)) {
    try {
      await fetch(hook, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json; charset=utf-8' },
        body: JSON.stringify({
          type: 'consultation',
          at: new Date(row.ts + CN_TZ).toISOString().replace('T', ' ').slice(0, 19),
          name: row.name || '（未填写称呼）',
          phone: row.phone,
          stage: row.stage,
          issue: row.issue,
          wechat: row.wechat,
          email: row.email,
          role: row.role,
          source: 'taxbridgelaw.com/contact',
        }),
      });
    } catch { /* 通知失败不阻断提交 */ }
  }

  return json({ ok: true, message: 'received' });
}
