(function () {
  'use strict';
  var TOKEN_KEY = 'tlb_stats_token';
  var $ = function (id) { return document.getElementById(id); };
  var token = '';
  try { token = sessionStorage.getItem(TOKEN_KEY) || ''; } catch (e) {}
  if (token) $('token').value = token;

  var days = $('days').value;

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function showErr(msg) {
    $('loginErr').textContent = msg || '';
    $('loginErr').hidden = !msg;
  }

  function load() {
    showErr('');
    var btn = $('loginBtn');
    btn.disabled = true; btn.textContent = '载入中…';
    var url = '/api/stats?token=' + encodeURIComponent(token) + '&days=' + encodeURIComponent(days);
    fetch(url, { cache: 'no-store' })
      .then(function (r) { return r.json().then(function (j) { return { status: r.status, data: j }; }); })
      .then(function (res) {
        btn.disabled = false; btn.textContent = '查看统计';
        if (res.status !== 200 || !res.data.ok) {
          showErr(res.data.error || ('读取失败（HTTP ' + res.status + '）'));
          $('login').hidden = false;
          $('dashboard').hidden = true;
          return;
        }
        try { sessionStorage.setItem(TOKEN_KEY, token); } catch (e) {}
        $('login').hidden = true;
        $('dashboard').hidden = false;
        render(res.data);
      })
      .catch(function (e) {
        btn.disabled = false; btn.textContent = '查看统计';
        showErr('网络错误或统计接口未部署：' + e.message);
      });
  }

  function render(d) {
    $('kpi-today-pv').textContent = d.today.pv.toLocaleString();
    $('kpi-today-uv').textContent = d.today.uv.toLocaleString();
    $('kpi-total-pv').textContent = d.total.pv.toLocaleString();
    $('kpi-total-uv').textContent = d.total.uv.toLocaleString();
    $('kpi-days').textContent = d.days;
    var t = new Date(d.generatedAt);
    $('kpi-updated').textContent = new Date(t.getTime() + 8 * 3600000).toISOString().slice(11, 16);

    drawChart(d.trend, d.days);
    drawBars('sources', d.sources, 'name', 'c', '次浏览');
    drawBars('countries', d.countries, 'country', 'c', '次浏览');

    var tb = document.querySelector('#pages-table tbody');
    tb.innerHTML = d.pages.length ? d.pages.map(function (p) {
      var name = p.title || p.path;
      return '<tr><td><a href="' + esc(p.path) + '" target="_blank" rel="noopener">' + esc(name) +
        '</a><br><span class="path">' + esc(p.path) + '</span></td><td>' + p.pv + '</td><td>' + p.uv + '</td></tr>';
    }).join('') : '<tr><td colspan="3" class="muted">暂无数据</td></tr>';
  }

  function drawBars(id, rows, key, val, unit) {
    var el = $(id);
    if (!rows || !rows.length) { el.innerHTML = '<p class="muted">暂无数据</p>'; return; }
    var max = Math.max.apply(null, rows.map(function (r) { return r[val]; })) || 1;
    el.innerHTML = rows.map(function (r) {
      var pct = Math.max(2, Math.round(r[val] / max * 100));
      return '<div class="bar-row"><div class="bar-label" title="' + esc(r[key]) + '">' + esc(r[key]) +
        '</div><div class="bar-track"><div class="bar-fill" style="width:' + pct + '%"></div></div>' +
        '<div class="bar-val">' + r[val] + ' ' + unit + '</div></div>';
    }).join('');
  }

  function drawChart(trend, days) {
    var el = $('chart');
    if (!trend || !trend.length) { el.innerHTML = '<p class="muted">暂无数据</p>'; return; }
    // 补齐缺失日期，保证曲线连续
    var map = {};
    trend.forEach(function (r) { map[r.day] = r; });
    var series = [];
    var start = Date.now() - (days - 1) * 86400000;
    for (var i = 0; i < days; i++) {
      var key = new Date(start + i * 86400000 + 8 * 3600000).toISOString().slice(0, 10);
      series.push(map[key] || { day: key, pv: 0, uv: 0 });
    }
    var W = 900, H = 280, pad = { l: 44, r: 16, t: 16, b: 34 };
    var cw = W - pad.l - pad.r, ch = H - pad.t - pad.b;
    var max = Math.max.apply(null, series.map(function (r) { return r.pv; })) || 1;
    function x(i) { return pad.l + (series.length === 1 ? cw / 2 : i * cw / (series.length - 1)); }
    function y(v) { return pad.t + ch - (v / max * ch); }
    function line(field) {
      return series.map(function (r, i) { return (i ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(r[field]).toFixed(1); }).join(' ');
    }
    var area = line('pv') + ' L' + x(series.length - 1).toFixed(1) + ' ' + (pad.t + ch) + ' L' + x(0).toFixed(1) + ' ' + (pad.t + ch) + ' Z';
    var grid = '';
    for (var g = 0; g <= 4; g++) {
      var gy = pad.t + ch * g / 4;
      grid += '<line x1="' + pad.l + '" y1="' + gy + '" x2="' + (W - pad.r) + '" y2="' + gy + '" class="grid"/>';
      grid += '<text x="' + (pad.l - 8) + '" y="' + (gy + 4) + '" class="axis" text-anchor="end">' + Math.round(max * (4 - g) / 4) + '</text>';
    }
    var step = Math.max(1, Math.ceil(series.length / 8));
    var labels = '';
    for (var j = 0; j < series.length; j += step) {
      labels += '<text x="' + x(j).toFixed(1) + '" y="' + (H - 10) + '" class="axis" text-anchor="middle">' + series[j].day.slice(5) + '</text>';
    }
    el.innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="访问趋势折线图">' + grid +
      '<path d="' + area + '" class="area"/><path d="' + line('pv') + '" class="pv-line"/>' +
      '<path d="' + line('uv') + '" class="uv-line"/>' + labels + '</svg>';
  }

  $('loginBtn').addEventListener('click', function () {
    token = $('token').value.trim();
    load();
  });
  $('token').addEventListener('keydown', function (e) { if (e.key === 'Enter') load(); });
  $('refresh').addEventListener('click', load);
  $('days').addEventListener('change', function () { days = $('days').value; if (!$('dashboard').hidden) load(); });
  if (token) load();
})();
