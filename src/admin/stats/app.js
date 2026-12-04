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

  // ---- 页签 ----
  document.querySelectorAll('.tab').forEach(function (btn) {
    btn.addEventListener('click', function () {
      document.querySelectorAll('.tab').forEach(function (b) { b.classList.remove('active'); });
      btn.classList.add('active');
      document.querySelectorAll('.tab-panel').forEach(function (p) { p.hidden = true; });
      $('tab-' + btn.dataset.tab).hidden = false;
    });
  });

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
    $('diag-days').textContent = d.days;
    var eng = d.eng;

    $('kpi-dur').textContent = eng && eng.views ? eng.avgDur + 's' : '—';
    $('kpi-read').textContent = eng && eng.views ? eng.readRate + '%' : '—';
    $('kpi-cta').textContent = eng && eng.views ? eng.ctaRate + '%' : '—';
    $('kpi-return').textContent = eng && eng.views ? eng.returnRate + '%' : '—';

    // ① 效果诊断
    if (eng && eng.views) {
      $('radar').hidden = false;
      $('diag-empty-panel').hidden = true;
      var dims = buildDims(eng);
      drawRadar(dims);
      drawDims(dims);
    } else {
      $('radar').hidden = true;
      $('dim-list').innerHTML = '';
      $('diag-empty-panel').hidden = false;
    }

    // ② 核心数据
    drawChart(d.trend, d.days);
    drawTable('pages-table', (d.pages || []).map(function (p) {
      return [p.title || p.path, p.path, p.pv, p.uv];
    }), function (c) {
      return '<tr><td><a href="' + esc(c[1]) + '" target="_blank" rel="noopener">' + esc(c[0]) +
        '</a><br><span class="path">' + esc(c[1]) + '</span></td><td>' + c[2] + '</td><td>' + c[3] + '</td></tr>';
    }, '<tr><td colspan="3" class="muted">暂无数据</td></tr>');
    drawTable('engaged-table', (eng && eng.pages) || [], function (p) {
      return '<tr><td><a href="' + esc(p.path) + '" target="_blank" rel="noopener">' + esc(p.title) +
        '</a><br><span class="path">' + esc(p.path) + '</span></td><td>' + p.avgDur + 's</td><td>' +
        Math.round(p.avgScroll) + '%</td><td>' + p.cta + '</td></tr>';
    }, '<tr><td colspan="4" class="muted">暂无数据（需先创建 engagement 表）</td></tr>');

    // ③ 观看来源
    drawBars('source-groups', d.sourceGroups, 'name', 'c', '次浏览');
    drawBars('sources', d.sources, 'name', 'c', '次浏览');
    var srcTotal = (d.sources || []).reduce(function (a, r) { return a + r.c; }, 0);
    drawTable('source-table', d.sources || [], function (r) {
      return '<tr><td>' + esc(r.name) + '</td><td>' + r.c + '</td><td>' +
        (srcTotal ? (r.c / srcTotal * 100).toFixed(1) : '0.0') + '%</td></tr>';
    }, '<tr><td colspan="3" class="muted">暂无数据</td></tr>');

    // ④ 观众画像
    drawBars('devices', (eng && eng.devices) || [], 'name', 'c', '次浏览');
    drawBars('countries', d.countries, 'country', 'c', '次浏览');
    drawBars('langs', d.langs, 'name', 'c', '次浏览');
    $('audio-return').textContent = eng && eng.views ? eng.returnRate + '%' : '—';
    $('audio-depth').textContent = eng && eng.views ? eng.avgDepth + ' 页' : '—';
    $('audio-nav').textContent = eng && eng.views ? eng.navRate + '%' : '—';
    $('audio-cta').textContent = eng && eng.views ? eng.ctaRate + '%' : '—';
  }

  function buildDims(eng) {
    function cap(v) { return Math.max(0, Math.min(100, Math.round(v))); }
    return [
      { label: '流量转化', score: cap(eng.navRate * 4),
        raw: '站内跳转率 ' + eng.navRate + '%', base: '参考：25% 得满分',
        desc: '访客从当前页继续点进其他页面的比例，反映内容是否引导继续阅读。' },
      { label: '互动表现', score: cap(eng.ctaRate * 10),
        raw: '咨询互动率 ' + eng.ctaRate + '%', base: '参考：10% 得满分',
        desc: '点击电话、微信、预约咨询或语言切换的浏览占比，反映咨询意向强度。' },
      { label: '内容深度', score: cap(eng.avgDur / 60 * 100),
        raw: '平均停留 ' + eng.avgDur + ' 秒', base: '参考：60 秒得满分',
        desc: '每次浏览的平均停留时长，长文阅读越充分得分越高。' },
      { label: '内容丰富度', score: cap(eng.avgDepth / 3 * 100),
        raw: '会话平均 ' + eng.avgDepth + ' 页', base: '参考：3 页得满分',
        desc: '一次会话中浏览的页面数，反映网站内容的串联能力。' },
      { label: '访客留存', score: cap(eng.returnRate * 4),
        raw: '回访占比 ' + eng.returnRate + '%', base: '参考：25% 得满分',
        desc: '对应小红书"涨粉"维度。网站无关注体系，用回访访客占比衡量老访客回流。' },
    ];
  }

  function drawDims(dims) {
    $('dim-list').innerHTML = dims.map(function (d) {
      var cls = d.score >= 70 ? 'good' : (d.score >= 40 ? 'mid' : 'low');
      return '<div class="dim ' + cls + '"><div class="dim-head"><strong>' + esc(d.label) +
        '</strong><span>' + d.score + '</span></div><div class="dim-track"><div class="dim-fill" style="width:' +
        d.score + '%"></div></div><p class="dim-raw">' + esc(d.raw) + ' <em>' + esc(d.base) + '</em></p>' +
        '<p class="dim-desc">' + esc(d.desc) + '</p></div>';
    }).join('');
  }

  function drawRadar(dims) {
    var W = 360, H = 330, cx = 180, cy = 158, R = 108;
    var n = dims.length;
    function point(i, r) {
      var a = (-90 + i * 360 / n) * Math.PI / 180;
      return [cx + r * Math.cos(a), cy + r * Math.sin(a)];
    }
    function poly(r) {
      var pts = [];
      for (var i = 0; i < n; i++) pts.push(point(i, r).map(function (v) { return v.toFixed(1); }).join(','));
      return pts.join(' ');
    }
    var grid = '';
    for (var g = 1; g <= 5; g++) grid += '<polygon points="' + poly(R * g / 5) + '" class="radar-grid"/>';
    var axes = '', labels = '';
    for (var i = 0; i < n; i++) {
      var p = point(i, R);
      axes += '<line x1="' + cx + '" y1="' + cy + '" x2="' + p[0].toFixed(1) + '" y2="' + p[1].toFixed(1) + '" class="radar-axis"/>';
      var lp = point(i, R + 30);
      var anchor = Math.abs(lp[0] - cx) < 12 ? 'middle' : (lp[0] > cx ? 'start' : 'end');
      labels += '<text x="' + lp[0].toFixed(1) + '" y="' + (lp[1] + 4).toFixed(1) + '" text-anchor="' + anchor +
        '" class="radar-label">' + esc(dims[i].label) + '</text>';
    }
    var dataPts = dims.map(function (d, i) {
      return point(i, R * d.score / 100).map(function (v) { return v.toFixed(1); }).join(',');
    }).join(' ');
    var dots = dims.map(function (d, i) {
      var p = point(i, R * d.score / 100);
      return '<circle cx="' + p[0].toFixed(1) + '" cy="' + p[1].toFixed(1) + '" r="3.5" class="radar-dot"/>';
    }).join('');
    $('radar').innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="五维效果诊断雷达图">' +
      grid + axes + '<polygon points="' + dataPts + '" class="radar-data"/>' + dots + labels + '</svg>';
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

  function drawTable(id, rows, rowFn, empty) {
    var tb = document.querySelector('#' + id + ' tbody');
    tb.innerHTML = rows && rows.length ? rows.map(rowFn).join('') : empty;
  }

  function drawChart(trend, days) {
    var el = $('chart');
    if (!trend || !trend.length) { el.innerHTML = '<p class="muted">暂无数据</p>'; return; }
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
