/* 预约咨询记录后台：GET /api/contacts?token=...&limit=...；DELETE /api/contacts */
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
  function selectedIds() {
    var nodes = $('list').querySelectorAll('input[data-sel]:checked');
    return Array.prototype.map.call(nodes, function (n) { return Number(n.value); });
  }
  function updateSelUI() {
    var boxes = $('list').querySelectorAll('input[data-sel]');
    var ids = selectedIds();
    $('checkAll').checked = boxes.length > 0 && ids.length === boxes.length;
    $('delSelected').hidden = ids.length === 0;
    $('delSelected').textContent = '删除所选（' + ids.length + ' 条）';
    Array.prototype.forEach.call($('list').querySelectorAll('.inq-item'), function (item) {
      var cb = item.querySelector('input[data-sel]');
      item.classList.toggle('selected', !!(cb && cb.checked));
    });
  }
  function show_login(err) {
    $('login').hidden = false;
    $('dashboard').hidden = true;
    if (err) $('loginErr').textContent = err;
  }

  function load(notice) {
    var limit = $('limit').value;
    $('summary').textContent = '正在读取…';
    fetch('/api/contacts?token=' + encodeURIComponent(token) + '&limit=' + limit, {
      headers: { 'Accept': 'application/json', 'X-Admin-Token': token }, cache: 'no-store'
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
        $('delBar').hidden = false;
        $('delNotice').textContent = notice || '';
        $('list').innerHTML = items.map(function (it) {
          var id = Number(it.id);
          var tags = [it.stage, it.role, it.lang === 'en' ? '英文表单' : '中文表单'].filter(Boolean)
            .map(function (t) { return '<span>' + esc(t) + '</span>'; }).join('');
          return '<article class="inq-item">'
            + '<div class="inq-head"><label class="inq-check"><input type="checkbox" data-sel value="' + id + '" aria-label="选择此条记录"></label>'
            + '<strong>' + esc(it.name || '（未填写称呼）') + '</strong>'
            + '<span class="meta">' + fmt(it.ts) + '</span><span class="meta">电话：' + esc(it.phone) + '</span></div>'
            + '<div class="inq-body">' + esc(it.issue) + '</div>'
            + (tags ? '<div class="inq-tags">' + tags + '</div>' : '')
            + '<div class="inq-actions">'
            + '<a href="tel:' + esc(it.phone.replace(/[^0-9+]/g, '')) + '">拨打电话</a>'
            + (it.wechat ? '<span class="meta">微信：' + esc(it.wechat) + '</span>' : '')
            + (it.email ? '<a href="mailto:' + esc(it.email) + '">发送邮件</a>' : '')
            + '<button type="button" class="inq-del" data-del="' + id + '">删除</button>'
            + '</div></article>';
        }).join('');
        updateSelUI();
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

  function removeIds(ids, label) {
    if (!ids.length) return;
    if (!window.confirm('确定删除' + label + '吗？删除后不可恢复。')) return;
    $('delNotice').textContent = '正在删除…';
    fetch('/api/contacts', {
      method: 'DELETE',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
        'X-Admin-Token': token
      },
      body: JSON.stringify({ ids: ids }),
      cache: 'no-store'
    })
      .then(function (r) {
        if (r.status === 401) throw new Error('口令不正确');
        return r.json().then(function (d) { if (!r.ok || d.error) throw new Error(d.error || '删除失败'); return d; });
      })
      .then(function (d) {
        load('已删除 ' + (d.deleted != null ? d.deleted : ids.length) + ' 条记录。');
      })
      .catch(function (e) {
        $('delNotice').textContent = '删除失败：' + (e.message || '请刷新重试');
        if (/口令/.test(e.message)) {
          sessionStorage.removeItem(TOKEN_KEY);
          show_login(e.message);
        }
      });
  }

  $('list').addEventListener('change', function (e) {
    if (e.target && e.target.matches('input[data-sel]')) updateSelUI();
  });
  $('list').addEventListener('click', function (e) {
    var btn = e.target && e.target.closest('button[data-del]');
    if (!btn) return;
    removeIds([Number(btn.getAttribute('data-del'))], '这条预约记录');
  });
  $('checkAll').addEventListener('change', function () {
    var checked = $('checkAll').checked;
    Array.prototype.forEach.call($('list').querySelectorAll('input[data-sel]'), function (n) { n.checked = checked; });
    updateSelUI();
  });
  $('delSelected').addEventListener('click', function () {
    var ids = selectedIds();
    removeIds(ids, '所选 ' + ids.length + ' 条记录');
  });

  $('loginBtn').addEventListener('click', function () {
    token = $('token').value.trim();
    sessionStorage.setItem(TOKEN_KEY, token);
    load();
  });
  $('token').addEventListener('keydown', function (e) { if (e.key === 'Enter') $('loginBtn').click(); });
  $('refresh').addEventListener('click', function () { load(); });
  $('limit').addEventListener('change', function () { load(); });
  if (token) load(); else show_login();
})();
