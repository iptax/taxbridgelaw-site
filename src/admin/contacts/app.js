/* 预约咨询记录后台：GET /api/contacts?token=...&limit=... */
(function () {
  'use strict';
  var TOKEN_KEY = 'tlb_admin_token';
  var token = sessionStorage.getItem(TOKEN_KEY) || '';
  var $ = function (id) { return document.getElementById(id); };

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function fmt(ts) {
    var d = new Date(Number(ts) + 8 * 3600000);
    return d.toISOString().replace('T', ' ').slice(0, 19);
  }

  function show_login(err) {
    $('login').hidden = false;
    $('dashboard').hidden = true;
    if (err) $('loginErr').textContent = err;
  }

  function load() {
    var limit = $('limit').value;
    $('summary').textContent = '正在读取…';
    fetch('/api/contacts?token=' + encodeURIComponent(token) + '&limit=' + limit, {
      headers: { 'Accept': 'application/json' }, cache: 'no-store'
    })
      .then(function (r) {
        if (r.status === 401) throw new Error('口令不正确');
        if (!r.ok) throw new Error('读取失败');
        return r.json();
      })
      .then(function (data) {
        if (data.error) throw new Error(data.error);
        $('login').hidden = true;
        $('dashboard').hidden = false;
        $('loginErr').textContent = '';
        var items = data.items || [];
        $('summary').textContent = '共 ' + (data.count || 0) + ' 条记录（北京时间，倒序）。请在 24 小时内跟进，沟通内容依法保密。';
        $('empty').hidden = items.length > 0;
        $('list').innerHTML = items.map(function (it) {
          var tags = [it.stage, it.role, it.lang === 'en' ? '英文表单' : '中文表单'].filter(Boolean)
            .map(function (t) { return '<span>' + esc(t) + '</span>'; }).join('');
          return '<article class="inq-item">'
            + '<div class="inq-head"><strong>' + esc(it.name || '（未填写称呼）') + '</strong>'
            + '<span class="meta">' + fmt(it.ts) + '</span><span class="meta">电话：' + esc(it.phone) + '</span></div>'
            + '<div class="inq-body">' + esc(it.issue) + '</div>'
            + (tags ? '<div class="inq-tags">' + tags + '</div>' : '')
            + '<div class="inq-actions">'
            + '<a href="tel:' + esc(it.phone.replace(/[^0-9+]/g, '')) + '">拨打电话</a>'
            + (it.wechat ? '<span class="meta">微信：' + esc(it.wechat) + '</span>' : '')
            + (it.email ? '<a href="mailto:' + esc(it.email) + '">发送邮件</a>' : '')
            + '</div></article>';
        }).join('');
      })
      .catch(function (e) {
        $('summary').textContent = '';
        if (/口令/.test(e.message)) {
          sessionStorage.removeItem(TOKEN_KEY);
          show_login(e.message);
        } else {
          $('summary').textContent = e.message || '读取失败';
        }
      });
  }

  $('loginBtn').addEventListener('click', function () {
    token = $('token').value.trim();
    sessionStorage.setItem(TOKEN_KEY, token);
    load();
  });
  $('token').addEventListener('keydown', function (e) { if (e.key === 'Enter') $('loginBtn').click(); });
  $('refresh').addEventListener('click', load);
  $('limit').addEventListener('change', load);
  if (token) load(); else show_login();
})();
