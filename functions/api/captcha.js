// 图形验证码：GET /api/captcha
// 同源生成 SVG 图片，答案经 AES-GCM 加密后写入 HttpOnly Cookie，不入库、不依赖第三方。
// 与 /api/contact 共用 verifyCaptcha()，校验通过后由 contact.js 清除 Cookie 实现一次性使用。
// 如需更强密钥，可在 Cloudflare Pages 环境变量中设置 CAPTCHA_SECRET。

const COOKIE_NAME = 'tbc_captcha';
const TTL_MS = 10 * 60 * 1000;
const DEFAULT_SECRET = 'taxbridgelaw-captcha-v1-20261224';
const ALPHABET = '23456789ABCDEFGHJKLMNPQRSTUVWXYZ';

function rnd(max) {
  return crypto.getRandomValues(new Uint8Array(1))[0] % max;
}

function randomCode() {
  const buf = new Uint8Array(4);
  crypto.getRandomValues(buf);
  let s = '';
  for (let i = 0; i < buf.length; i++) s += ALPHABET[buf[i] % ALPHABET.length];
  return s;
}

function randomNonce() {
  const buf = new Uint8Array(8);
  crypto.getRandomValues(buf);
  return b64url(buf);
}

function b64url(bytes) {
  let s = '';
  for (let i = 0; i < bytes.length; i++) s += String.fromCharCode(bytes[i]);
  return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

function unb64url(str) {
  let s = String(str).replace(/-/g, '+').replace(/_/g, '/');
  while (s.length % 4) s += '=';
  const bin = atob(s);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

async function keyOf(env) {
  const raw = new TextEncoder().encode((env && env.CAPTCHA_SECRET) || DEFAULT_SECRET);
  const digest = await crypto.subtle.digest('SHA-256', raw);
  return crypto.subtle.importKey('raw', digest, { name: 'AES-GCM' }, false, ['encrypt', 'decrypt']);
}

async function seal(obj, key) {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const data = new TextEncoder().encode(JSON.stringify(obj));
  const ct = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, key, data));
  const all = new Uint8Array(iv.length + ct.length);
  all.set(iv, 0);
  all.set(ct, iv.length);
  return b64url(all);
}

async function open(token, key) {
  const bytes = unb64url(token);
  if (bytes.length <= 12) return null;
  const iv = bytes.slice(0, 12);
  const ct = bytes.slice(12);
  const data = await crypto.subtle.decrypt({ name: 'AES-GCM', iv }, key, ct);
  return JSON.parse(new TextDecoder().decode(data));
}

function svgOf(code) {
  const W = 132, H = 46;
  const colors = ['#5a3a1b', '#8a5a2b', '#3f4a3c', '#6b4a3a', '#2f4f5f'];
  const out = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Verification code">',
    '<rect width="' + W + '" height="' + H + '" fill="#f6f2ea"/>'
  ];
  for (let i = 0; i < 4; i++) {
    out.push('<path d="M' + rnd(W) + ' ' + rnd(H) + ' Q' + rnd(W) + ' ' + rnd(H) + ' ' + rnd(W) + ' ' + rnd(H) +
      '" fill="none" stroke="#c9b8a2" stroke-width="1.2" opacity="0.75"/>');
  }
  for (let i = 0; i < 16; i++) {
    out.push('<circle cx="' + rnd(W) + '" cy="' + rnd(H) + '" r="1" fill="#b9a68f" opacity="0.6"/>');
  }
  for (let i = 0; i < code.length; i++) {
    const x = 18 + i * 28;
    const y = 31 + (rnd(9) - 4);
    const rot = rnd(36) - 18;
    const size = 25 + rnd(5);
    out.push('<text x="' + x + '" y="' + y + '" transform="rotate(' + rot + ' ' + x + ' ' + y + ')" ' +
      'font-family="Georgia, \'Times New Roman\', serif" font-size="' + size + '" font-weight="700" fill="' +
      colors[rnd(colors.length)] + '">' + code[i] + '</text>');
  }
  out.push('</svg>');
  return out.join('');
}

function cookieFlags(request, extra) {
  const secure = (request && request.url || '').indexOf('https://') === 0 ? '; Secure' : '';
  return '; Path=/; HttpOnly; SameSite=Lax' + secure + (extra || '');
}

export function clearCaptchaCookie(request) {
  return COOKIE_NAME + '=' + cookieFlags(request, '; Max-Age=0');
}

export async function verifyCaptcha(request, env, input) {
  const cookie = request.headers.get('Cookie') || '';
  const m = cookie.match(/(?:^|;\s*)tbc_captcha=([^;]+)/);
  if (!m) return false;
  let token;
  try { token = decodeURIComponent(m[1]); } catch { return false; }
  try {
    const obj = await open(token, await keyOf(env));
    if (!obj || !obj.c || !obj.e || Date.now() > Number(obj.e)) return false;
    const expected = String(obj.c).toUpperCase();
    const given = String(input == null ? '' : input).trim().toUpperCase();
    if (given.length !== expected.length) return false;
    let diff = 0;
    for (let i = 0; i < expected.length; i++) diff |= expected.charCodeAt(i) ^ given.charCodeAt(i);
    return diff === 0;
  } catch {
    return false;
  }
}

export async function onRequestGet({ request, env }) {
  const code = randomCode();
  const token = await seal({ c: code, e: Date.now() + TTL_MS, n: randomNonce() }, await keyOf(env));
  return new Response(svgOf(code), {
    status: 200,
    headers: {
      'Content-Type': 'image/svg+xml; charset=utf-8',
      'Cache-Control': 'no-store, no-cache, must-revalidate, private',
      'Set-Cookie': COOKIE_NAME + '=' + encodeURIComponent(token) + cookieFlags(request, '; Max-Age=600'),
      'X-Content-Type-Options': 'nosniff',
    },
  });
}
