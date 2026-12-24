// 预约咨询表单接收：POST /api/contact
// 同源接口，数据写入 Cloudflare D1（绑定名 DB），不再依赖境外第三方表单服务。
// 表结构见根目录 schema.sql 的 contacts 表。
// 可选通知：如设置环境变量 CONTACT_WEBHOOK，会向其 POST 一条 JSON 通知
// （可填企业微信/钉钉/飞书机器人或自建邮件网关地址）；未设置不影响提交成功。
// 可选人机验证：如设置环境变量 TURNSTILE_SECRET_KEY，则额外校验 Cloudflare Turnstile。
// 图形验证码：默认启用，由 /api/captcha 签发并写入 HttpOnly Cookie，见 functions/api/captcha.js。
import { verifyCaptcha, clearCaptchaCookie } from './captcha.js';

const DAY_MS = 86400000;
const CN_TZ = 8 * 3600000;
const ALLOWED_HOSTS = ['taxbridgelaw.com', 'localhost', '127.0.0.1'];

function json(obj, status = 200, extraHeaders) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
      ...(extraHeaders || {}),
    },
  });
}

function clean(v, max) {
  return String(v == null ? '' : v).trim().slice(0, max);
}

function validPhone(p) {
  // 宽进：先去掉常见分隔符、国家码符号与"转分机"字样，再校验 6–20 位数字
  // 覆盖中国大陆手机/固话/400/800、86 开头无 + 号、带区号或分机，以及各国本地或国际号码
  const s = String(p || '').trim()
    .replace(/[\s()\-–—+.]/g, '')
    .replace(/(转|分机|ext\.?|x)\s*\d*$/i, '');
  return /^[0-9]{6,20}$/.test(s);
}

function isSpamText(text) {
  // 已知垃圾推广域名/短链与营销话术：直接拒
  if (/\b(siteindex\.pro|myxa\.cc|bit\.ly|tinyurl\.com|t\.co|goo\.gl)\b/i.test(text)) return true;
  if (/SCAM SERVICE|Google'?s Search Index|Feature .{0,80} in Google|SEO service|backlink|buy followers|cheap seo/i.test(text)) return true;
  // 境外社媒投放话术（如 "Message me on Telegram Darymarket"）
  if (/message me on (telegram|whatsapp|signal|skype)|(telegram|whatsapp)\s+[A-Za-z]+|\b(t\.me\/|wa\.me\/)/i.test(text)) return true;
  // 普通外链不一刀切：真人可能贴多条政策/文书链接，仅拒批量塞 4 条以上链接的投放
  // https://www.xxx 只算 1 条，避免重复计数误伤
  const withScheme = (text.match(/https?:\/\//gi) || []).length;
  const bareWww = (text.match(/(^|[\s(])www\./gi) || []).length;
  return withScheme + bareWww >= 4;
}

// 官方来源白名单：本站、律所官网、政府/税务机关（*.gov.cn）、中国法院网
const OFFICIAL_EXACT = ['taxbridgelaw.com', 'sgla.com', 'chinacourt.org'];
const OFFICIAL_SUFFIX = ['.gov.cn', '.taxbridgelaw.com', '.sgla.com', '.chinacourt.org'];

function isOfficialHost(h) {
  return OFFICIAL_EXACT.indexOf(h) !== -1 || OFFICIAL_SUFFIX.some(function (s) { return h.endsWith(s); });
}

// 提取留言中的 http(s):// 与裸 www. 链接，返回非官方域名列表
function unofficialLinkHosts(text) {
  const matches = text.match(/(?:https?:\/\/|(?:\s|^|\()www\.)[^\s<>"'）)]+/gi) || [];
  const bad = [];
  for (const raw of matches) {
    const s = raw.trim().replace(/^[(\s]+/, '');
    let host = '';
    try {
      host = new URL(/^https?:\/\//i.test(s) ? s : 'https://' + s).hostname.toLowerCase().replace(/^www\./, '');
    } catch {
      if (bad.indexOf(s.slice(0, 60)) === -1) bad.push(s.slice(0, 60));
      continue;
    }
    if (!isOfficialHost(host) && bad.indexOf(host) === -1) bad.push(host);
  }
  return bad;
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
    if (host && ALLOWED_HOSTS.indexOf(host) === -1) return json({ ok: false, error: 'origin', message: '请从本站页面提交表单' }, 403);
  }
  const fetchSite = request.headers.get('Sec-Fetch-Site') || '';
  if (fetchSite && fetchSite !== 'same-origin' && fetchSite !== 'same-site' && fetchSite !== 'none') {
    return json({ ok: false, error: 'origin', message: '请从本站页面提交表单' }, 403);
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

  // 不再使用"提交耗时"时间陷阱：浏览器缓存旧版脚本或自动填充都可能让真人被误判为机器人。
  // 反垃圾改由 honeypot + 同源校验 + 已知推广特征 + 滑动限流 + 同号去重共同承担，对真人零干扰。
  const phone = clean(d.phone, 40);
  const issue = clean(d.issue, 4000);
  const consent = clean(d.consent, 10);

  if (!validPhone(phone)) return json({ ok: false, error: 'phone', message: '联系电话格式不正确' }, 400);
  if (issue.length < 4) return json({ ok: false, error: 'issue', message: '情况简述至少需填写 4 个字' }, 400);
  if (consent !== 'yes' && consent !== 'true' && consent !== 'on' && consent !== '1') {
    return json({ ok: false, error: 'consent', message: '请先同意隐私政策' }, 400);
  }

  // 图形验证码：默认强制校验；正确后由成功响应清除 Cookie，实现一次性使用
  if (!(await verifyCaptcha(request, env, clean(d.captcha_code, 12)))) {
    return json({
      ok: false,
      error: 'captcha',
      message: '图形验证码不正确或已过期，请点击“换一张”后重新输入',
    }, 400, { 'Set-Cookie': clearCaptchaCookie(request) });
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

  // 反垃圾：只拦截已知推广域名、营销话术与批量外链投放
  const allText = [row.name, row.phone, row.stage, row.issue, row.wechat, row.email, row.role].join(' ');
  if (isSpamText(allText)) return json({ ok: false, error: 'spam', message: '留言含疑似推广链接或批量投放链接' }, 400);

  // 官方来源校验：仅允许政府/税务机关等官方网址，非官方链接不予通过并说明原因
  const badHosts = unofficialLinkHosts(allText);
  if (badHosts.length) {
    return json({
      ok: false,
      error: 'link',
      message: '仅允许政府/税务机关等官方网址（如 chinatax.gov.cn、*.gov.cn、sgla.com）；检测到非官方链接：' + badHosts.join('、'),
      hosts: badHosts,
    }, 400);
  }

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
      // 全局滑动窗口限流：仅在异常刷屏时触发，正常咨询量不会碰到
      const busy10m = await env.DB.prepare(
        'SELECT COUNT(*) AS n FROM contacts WHERE ts>?'
      ).bind(row.ts - 600000).first();
      if (busy10m && Number(busy10m.n) >= 40) return json({ ok: false, error: 'rate_limit' }, 429);

      const busy24h = await env.DB.prepare(
        'SELECT COUNT(*) AS n FROM contacts WHERE ts>?'
      ).bind(row.ts - DAY_MS).first();
      if (busy24h && Number(busy24h.n) >= 300) return json({ ok: false, error: 'rate_limit' }, 429);

      // 同一手机号 3 分钟内重复提交只记一次，防止误触/刷屏
      const recent = await env.DB.prepare(
        'SELECT 1 FROM contacts WHERE phone=? AND ts>? LIMIT 1'
      ).bind(row.phone, row.ts - 180000).first();
      if (recent) return json({ ok: true, dedup: true }, 200, { 'Set-Cookie': clearCaptchaCookie(request) });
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

  return json({ ok: true, message: 'received' }, 200, { 'Set-Cookie': clearCaptchaCookie(request) });
}
