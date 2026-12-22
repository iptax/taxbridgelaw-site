// 预约咨询表单接收：POST /api/contact
// 同源接口，数据写入 Cloudflare D1（绑定名 DB），不再依赖境外第三方表单服务。
// 表结构见根目录 schema.sql 的 contacts 表。
// 可选通知：如设置环境变量 CONTACT_WEBHOOK，会向其 POST 一条 JSON 通知
// （可填企业微信/钉钉/飞书机器人或自建邮件网关地址）；未设置不影响提交成功。
// 可选人机验证：如设置环境变量 TURNSTILE_SECRET_KEY，则强制校验 Cloudflare Turnstile。

const DAY_MS = 86400000;
const CN_TZ = 8 * 3600000;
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

function clean(v, max) {
  return String(v == null ? '' : v).trim().slice(0, max);
}

function validPhone(p) {
  const s = String(p || '').trim().replace(/[\s()-]/g, '');
  // 中国大陆手机号 / 带 + 的国际号码 / 中国大陆固话（区号+号码）
  return /^1[3-9]\d{9}$/.test(s)
    || /^\+[1-9]\d{6,14}$/.test(s)
    || /^0\d{9,11}$/.test(s);
}

function isSpamText(text) {
  // 拦截外链、短链域名及常见 SEO/诈骗营销话术
  return /https?:\/\/|www\./i.test(text)
    || /\b(siteindex\.pro|myxa\.cc)\b/i.test(text)
    || /SCAM SERVICE|Google'?s Search Index|Feature .{0,80} in Google|SEO service|backlink/i.test(text);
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
    if (host && ALLOWED_HOSTS.indexOf(host) === -1) return json({ ok: false, error: 'origin' }, 403);
  }
  const fetchSite = request.headers.get('Sec-Fetch-Site') || '';
  if (fetchSite && fetchSite !== 'same-origin' && fetchSite !== 'none') {
    return json({ ok: false, error: 'origin' }, 403);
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

  // honeypot：真人看不到该字段，机器人填满即丢弃（对用户显示为成功，避免泄露判断逻辑）
  if (clean(d.website, 200) || clean(d.company_website, 200)) {
    return json({ ok: true, skip: true });
  }

  // 时间陷阱：页面加载到提交不足 2 秒，基本可判定为脚本直发
  const startedAt = Number(clean(d.t, 20));
  if (Number.isFinite(startedAt) && startedAt > 0 && Date.now() - startedAt < 2000) {
    return json({ ok: false, error: 'too_fast' }, 400);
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

  // 反垃圾：留言或联系方式中出现外链、短链、SEO 营销话术即拒收
  const allText = [row.name, row.phone, row.stage, row.issue, row.wechat, row.email, row.role].join(' ');
  if (isSpamText(allText)) return json({ ok: false, error: 'spam' }, 400);

  // 可选 Cloudflare Turnstile：仅当配置了 TURNSTILE_SECRET_KEY 时启用
  if (env.TURNSTILE_SECRET_KEY) {
    const captcha = clean(d['cf-turnstile-response'], 2000);
    if (!captcha) return json({ ok: false, error: 'captcha' }, 400);
    try {
      const ip = (request.headers.get('CF-Connecting-IP') || '').trim();
      const body = new URLSearchParams({ secret: env.TURNSTILE_SECRET_KEY, response: captcha });
      if (ip) body.set('remoteip', ip);
      const vr = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: body.toString(),
      });
      const result = await vr.json();
      if (!result || result.success !== true) return json({ ok: false, error: 'captcha' }, 400);
    } catch {
      return json({ ok: false, error: 'captcha' }, 400);
    }
  }

  if (env.DB) {
    try {
      // 全局滑动窗口限流：10 分钟内最多 15 条，24 小时内最多 100 条
      const busy10m = await env.DB.prepare(
        'SELECT COUNT(*) AS n FROM contacts WHERE ts>?'
      ).bind(row.ts - 600000).first();
      if (busy10m && Number(busy10m.n) >= 15) return json({ ok: false, error: 'rate_limit' }, 429);

      const busy24h = await env.DB.prepare(
        'SELECT COUNT(*) AS n FROM contacts WHERE ts>?'
      ).bind(row.ts - DAY_MS).first();
      if (busy24h && Number(busy24h.n) >= 100) return json({ ok: false, error: 'rate_limit' }, 429);

      // 同一手机号 10 分钟内重复提交只记一次，防止误触/刷屏
      const recent = await env.DB.prepare(
        'SELECT 1 FROM contacts WHERE phone=? AND ts>? LIMIT 1'
      ).bind(row.phone, row.ts - 600000).first();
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
