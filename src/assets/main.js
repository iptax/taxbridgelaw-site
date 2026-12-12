/* 成都税务律师 · 极简交互脚本。所有正文、问答、卡片均已在 HTML 源码中，脚本只负责导航与表单。 */
(function () {
  'use strict';

  /* 手机菜单 */
  var toggle = document.querySelector('.menu-toggle');
  var panel = document.getElementById('mobileMenu');
  function closeMenu() {
    if (!panel || !toggle) return;
    panel.classList.remove('open');
    toggle.classList.remove('open');
    panel.setAttribute('aria-hidden', 'true');
    toggle.setAttribute('aria-expanded', 'false');
    toggle.setAttribute('aria-label', '打开菜单');
  }
  if (toggle && panel) {
    toggle.addEventListener('click', function () {
      var open = !panel.classList.contains('open');
      panel.classList.toggle('open', open);
      toggle.classList.toggle('open', open);
      panel.setAttribute('aria-hidden', String(!open));
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? '关闭菜单' : '打开菜单');
    });
    panel.addEventListener('click', function (e) { if (e.target.closest('a')) closeMenu(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeMenu(); });
    window.addEventListener('resize', function () { if (window.innerWidth > 1000) closeMenu(); });
  }

  /* 分享链接的 sharecode 透传：仅影响点击跳转，不影响 HTML 源码中的规范链接 */
  var sharecode = new URLSearchParams(location.search).get('sharecode');
  if (sharecode) {
    Array.prototype.forEach.call(document.querySelectorAll('a[href]'), function (a) {
      var href = a.getAttribute('href');
      if (!href || href.charAt(0) === '#' || href.indexOf('sharecode=') !== -1) return;
      if (/^(mailto:|tel:|https?:|\/\/)/i.test(href)) return;
      try {
        var u = new URL(href, location.href);
        u.searchParams.set('sharecode', sharecode);
        a.setAttribute('href', u.pathname + u.search + u.hash);
      } catch (e) { /* 忽略异常链接 */ }
    });
  }

  /* 复制微信号 */
  var copyBtn = document.getElementById('copyWechat');
  if (copyBtn) {
    copyBtn.addEventListener('click', function () {
      var value = copyBtn.getAttribute('data-wechat') || '';
      function done() {
        var old = copyBtn.textContent;
        copyBtn.textContent = '已复制';
        setTimeout(function () { copyBtn.textContent = old; }, 1800);
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(value).then(done, function () { fallback(value, done); });
      } else { fallback(value, done); }
    });
  }
  function fallback(text, cb) {
    var ta = document.createElement('textarea');
    ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); cb(); } catch (e) { /* 忽略 */ }
    document.body.removeChild(ta);
  }

  /* 预约表单：网页模式走 FormSubmit，本地文件模式降级为邮件预填 */
  var form = document.getElementById('contactForm');
  if (form) {
    form.addEventListener('submit', function (e) {
      var status = document.getElementById('formStatus');
      var consent = form.querySelector('input[name="consent"]');
      if (consent && !consent.checked) {
        e.preventDefault();
        if (status) status.textContent = '请先阅读并同意《隐私政策》。';
        return;
      }
      if (location.protocol === 'file:') {
        e.preventDefault();
        var parts = [];
        Array.prototype.forEach.call(form.elements, function (el) {
          if (!el.name || !el.value || el.type === 'hidden') return;
          parts.push(encodeURIComponent(el.name) + '=' + encodeURIComponent(el.value));
        });
        window.location.href = 'mailto:taiping.zeng@sgla.com?subject=' +
          encodeURIComponent('网站预约咨询 - 成都税务律师') + '&body=' + parts.join('%0A');
        if (status) status.textContent = '已打开邮件客户端，请发送邮件完成预约。';
        return;
      }
      if (status) status.textContent = '正在提交，请稍候…';
      var data = new FormData(form);
      var controller = new AbortController();
      var timer = setTimeout(function () { controller.abort(); }, 15000);
      fetch(form.action, { method: 'POST', body: data,
        headers: { 'Accept': 'application/json' }, signal: controller.signal })
        .then(function (r) { if (!r.ok) throw new Error('submit failed'); return r.json(); })
        .then(function () {
          clearTimeout(timer);
          form.reset();
          var ok = document.getElementById('formSuccess');
          if (ok) ok.hidden = false;
          if (status) status.textContent = '已收到您的预约信息。我们会尽快与您联系。';
        })
        .catch(function () {
          clearTimeout(timer);
          if (status) status.textContent = '提交未成功，请直接电话咨询 139 0823 0232，或通过律所邮箱 taiping.zeng@sgla.com 联系。';
        });
      e.preventDefault();
    });
  }

  /* 律师专栏：按业务领域 + 文章类型组合筛选（两维同时满足） */
  var feed = document.getElementById('blogFeed');
  var filters = document.getElementById('blogFilters');
  if (feed && filters) {
    var state = { area: 'all', type: 'all' };
    var chips = filters.querySelectorAll('.chip');
    var rows = feed.querySelectorAll('.post-row');
    var status = document.getElementById('filterStatus');
    function applyFilter() {
      var shown = 0;
      Array.prototype.forEach.call(rows, function (row) {
        var okArea = state.area === 'all' || row.getAttribute('data-area') === state.area;
        var okType = state.type === 'all' || row.getAttribute('data-type') === state.type;
        var visible = okArea && okType;
        row.style.display = visible ? '' : 'none';
        if (visible) shown++;
      });
      if (status) {
        status.textContent = (state.area === 'all' && state.type === 'all')
          ? '共 ' + shown + ' 篇文章'
          : '当前筛选显示 ' + shown + ' 篇文章';
      }
    }
    Array.prototype.forEach.call(chips, function (chip) {
      chip.addEventListener('click', function () {
        var group = chip.closest('.filter-chips');
        var kind = group ? group.getAttribute('data-filter-kind') : '';
        if (!kind) return;
        Array.prototype.forEach.call(group.querySelectorAll('.chip'), function (c) {
          c.classList.toggle('is-active', c === chip);
        });
        state[kind] = chip.getAttribute('data-filter') || 'all';
        applyFilter();
      });
    });
    // 从服务页推荐卡片带锚点进入时（如 /blog/#f-audit），自动激活对应领域筛选
    var hash = (location.hash || '').replace('#', '');
    if (hash.indexOf('f-') === 0) {
      var target = document.getElementById(hash);
      if (target && target.classList.contains('chip')) {
        Array.prototype.forEach.call(chips, function (c) { c.classList.remove('is-active'); });
        target.classList.add('is-active');
        state.area = target.getAttribute('data-filter') || 'all';
      }
    }
    applyFilter();
  }
})();
