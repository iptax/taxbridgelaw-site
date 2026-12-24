/* 成都税务律师 · 极简交互脚本。所有正文、问答、卡片均已在 HTML 源码中，脚本只负责导航与表单。 */
(function () {
  'use strict';

  /* 国际化：英文页面使用英文交互提示（报告 V38：修复英文页中文提示） */
  var isEnglish = (document.documentElement.lang || '').toLowerCase().indexOf('en') === 0;
  var MSG = isEnglish ? {
    openMenu: 'Open menu', closeMenu: 'Close menu', copied: 'Copied',
    consentRequired: 'Please read and accept the Privacy Policy first.',
    submitting: 'Submitting, please wait…',
    success: 'Your request has been received. We will contact you shortly.',
    failed: 'Submission failed. Please call +86 139 0823 0232 or email taiping.zeng@sgla.com.',
    invalidPhone: 'Please enter a valid phone number (6–20 digits, with or without country code).',
    shortIssue: 'Please enter a brief description of at least 4 characters.',
    spam: 'Your message appears to contain promotional links. Please remove them and try again, or call +86 139 0823 0232 directly.',
    nonOfficialLink: 'Your message contains a non-official link. Only official government/tax authority websites (e.g. chinatax.gov.cn, *.gov.cn, sgla.com) are allowed. Please remove it and try again.',
    tooFast: 'Submitted too quickly. Please wait a moment and try again.',
    rateLimit: 'The form is busy right now. Please try again shortly, or call +86 139 0823 0232.',
    captcha: 'The verification code is incorrect or expired. Please click Refresh and try again.',
    mailtoOpened: 'Your email client has opened. Please send the message to complete your request.',
    allArticles: 'Showing all %d articles',
    filteredArticles: 'Showing %d filtered articles',
    emptyArticles: 'No articles match the current filters. Please select another category.'
  } : {
    openMenu: '打开菜单', closeMenu: '关闭菜单', copied: '已复制',
    consentRequired: '请先阅读并同意《隐私政策》。',
    submitting: '正在提交，请稍候…',
    success: '已收到您的预约信息。我们会尽快与您联系。',
    failed: '提交未成功，请直接电话咨询 139 0823 0232，或通过律所邮箱 taiping.zeng@sgla.com 联系。',
    invalidPhone: '请填写有效的联系电话（6–20 位数字，可含国家码或区号）。',
    shortIssue: '情况简述至少需填写 4 个字，请补充后再提交。',
    spam: '留言含疑似推广链接，请删除链接后重试；也可直接致电 139 0823 0232。',
    nonOfficialLink: '留言含非官方链接，仅允许政府/税务机关等官方网址（如 chinatax.gov.cn、*.gov.cn、sgla.com），请删除后重试。',
    tooFast: '提交过快，请稍等片刻再试；也可直接致电 139 0823 0232。',
    rateLimit: '当前提交较多，请稍后重试；也可直接致电 139 0823 0232。',
    captcha: '图形验证码不正确或已过期，请点击“换一张”后重新输入。',
    mailtoOpened: '已打开邮件客户端，请发送邮件完成预约。',
    allArticles: '共 %d 篇文章',
    filteredArticles: '当前筛选显示 %d 篇文章',
    emptyArticles: '当前筛选下没有文章，请选择其他领域或类型。'
  };

  /* 手机菜单 */
  var toggle = document.querySelector('.menu-toggle');
  var panel = document.getElementById('mobileMenu');
  function closeMenu() {
    if (!panel || !toggle) return;
    panel.classList.remove('open');
    toggle.classList.remove('open');
    panel.setAttribute('aria-hidden', 'true');
    toggle.setAttribute('aria-expanded', 'false');
    toggle.setAttribute('aria-label', MSG.openMenu);
  }
  if (toggle && panel) {
    toggle.setAttribute('aria-label', MSG.openMenu);
    toggle.addEventListener('click', function () {
      var open = !panel.classList.contains('open');
      panel.classList.toggle('open', open);
      toggle.classList.toggle('open', open);
      panel.setAttribute('aria-hidden', String(!open));
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? MSG.closeMenu : MSG.openMenu);
    });
    panel.addEventListener('click', function (e) { if (e.target.closest('a')) closeMenu(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeMenu(); });
    window.addEventListener('resize', function () { if (window.innerWidth > 1000) closeMenu(); });
  }

  /* 顶部「服务领域」下拉菜单（V38.1）：点击展开/收起，点击外部与 Esc 关闭。
     CSS 已支持悬停与 :focus-within 展开；这里补齐触屏点击与键盘可用性。 */
  var dropdowns = Array.prototype.slice.call(document.querySelectorAll('.nav-dropdown'));
  function closeDropdowns(except) {
    dropdowns.forEach(function (d) {
      if (d === except) return;
      d.classList.remove('open');
      var b = d.querySelector('.nav-dropdown-btn');
      if (b) b.setAttribute('aria-expanded', 'false');
    });
  }
  dropdowns.forEach(function (d) {
    var btn = d.querySelector('.nav-dropdown-btn');
    if (!btn) return;
    btn.addEventListener('click', function (e) {
      e.preventDefault();
      var open = !d.classList.contains('open');
      closeDropdowns(d);
      d.classList.toggle('open', open);
      btn.setAttribute('aria-expanded', String(open));
    });
    d.addEventListener('click', function (e) { if (e.target.closest('a')) closeDropdowns(); });
  });
  document.addEventListener('click', function (e) {
    if (!e.target.closest('.nav-dropdown')) closeDropdowns();
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { closeDropdowns(); var fb = document.querySelector('.nav-dropdown.open .nav-dropdown-btn'); if (fb) fb.focus(); }
  });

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
        var old = copyBtn.getAttribute('data-label') || copyBtn.textContent;
        copyBtn.setAttribute('data-label', old);
        copyBtn.textContent = MSG.copied;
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

  /* 预约表单（V40）：网页模式提交到本站同源 /api/contact（写入 D1），
     不再依赖境外第三方 FormSubmit（在中国大陆常出现连接超时）。
     本地 file: 预览模式降级为邮件预填。 */
  var form = document.getElementById('contactForm');
  if (form) {
    // 页面加载时记录起始时间；仅为空时补写，避免覆盖已有时间戳
    var tField = form.querySelector('input[name="t"]');
    if (tField && !tField.value) tField.value = String(Date.now());
    // 图形验证码：点击图片或「换一张」重新签发（服务端写入新的 HttpOnly Cookie）
    var captchaImg = document.getElementById('captchaImg');
    var captchaBtn = document.getElementById('captchaRefresh');
    var captchaInput = form.querySelector('input[name="captcha_code"]');
    function refreshCaptcha() {
      if (captchaInput) captchaInput.value = '';
      if (captchaImg) captchaImg.src = '/api/captcha?r=' + Date.now();
    }
    if (captchaImg) captchaImg.addEventListener('click', refreshCaptcha);
    if (captchaBtn) captchaBtn.addEventListener('click', refreshCaptcha);
    var submitting = false;
    form.addEventListener('submit', function (e) {
      var status = document.getElementById('formStatus');
      var submitBtn = form.querySelector('button[type="submit"]');
      var consent = form.querySelector('input[name="consent"]');
      if (consent && !consent.checked) {
        e.preventDefault();
        if (status) status.textContent = MSG.consentRequired;
        return;
      }
      if (submitting) { e.preventDefault(); return; }
      if (location.protocol === 'file:') {
        e.preventDefault();
        var parts = [];
        Array.prototype.forEach.call(form.elements, function (el) {
          if (!el.name || !el.value || el.type === 'hidden' || el.type === 'checkbox') return;
          parts.push(encodeURIComponent(el.name) + '=' + encodeURIComponent(el.value));
        });
        window.location.href = 'mailto:taiping.zeng@sgla.com?subject=' +
          encodeURIComponent(isEnglish ? 'Website consultation request' : '网站预约咨询 - 成都税务律师') + '&body=' + parts.join('%0A');
        if (status) status.textContent = MSG.mailtoOpened;
        return;
      }
      e.preventDefault();
      submitting = true;
      if (submitBtn) { submitBtn.disabled = true; submitBtn.setAttribute('aria-busy', 'true'); }
      if (status) status.textContent = MSG.submitting;
      var payload = {};
      Array.prototype.forEach.call(form.elements, function (el) {
        if (!el.name) return;
        if (el.type === 'checkbox') { payload[el.name] = el.checked ? (el.value || 'yes') : ''; return; }
        if (!el.value) return;
        payload[el.name] = el.value;
      });
      var controller = new AbortController();
      var timer = setTimeout(function () { controller.abort(); }, 15000);
      fetch(form.action || '/api/contact', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json; charset=utf-8', 'Accept': 'application/json' },
        body: JSON.stringify(payload),
        signal: controller.signal
      })
        .then(function (r) {
          return r.json().catch(function () { return {}; }).then(function (j) {
            if (!r.ok) { var err = new Error('submit failed'); err.code = j.error; err.hosts = j.hosts; throw err; }
            return j;
          });
        })
        .then(function (res) {
          clearTimeout(timer);
          // 本站接口成功返回 {"ok": true}（dedup/skip 也视为成功，避免重复提交报错）
          if (!res || res.ok !== true) throw new Error('business failure');
          form.reset();
          refreshCaptcha();
          var okBox = document.getElementById('formSuccess');
          if (okBox) okBox.hidden = false;
          if (status) status.textContent = MSG.success;
        })
        .catch(function (err) {
          clearTimeout(timer);
          // 失败时保留客户已填写内容，并附诊断码，便于快速定位是校验、网络还是服务端问题
          var code = err && err.code;
          var tip = code === 'phone' ? MSG.invalidPhone
            : code === 'issue' ? MSG.shortIssue
            : code === 'spam' ? MSG.spam
            : code === 'link' ? MSG.nonOfficialLink + (err && err.hosts && err.hosts.length ? (isEnglish ? ' (' : '（') + err.hosts.join('、') + (isEnglish ? ')' : '）') : '')
            : code === 'too_fast' ? MSG.tooFast
            : code === 'rate_limit' ? MSG.rateLimit
            : code === 'captcha' ? MSG.captcha
            : MSG.failed;
          if (code === 'captcha') refreshCaptcha();
          if (status) {
            status.textContent = tip + (code ? (isEnglish ? ' [Code: ' : '（诊断码：') + String(code) + (isEnglish ? ']' : '）') : '');
          }
        })
        .then(function () {
          submitting = false;
          if (submitBtn) { submitBtn.disabled = false; submitBtn.removeAttribute('aria-busy'); }
        });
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

    function syncPressed(group) {
      if (!group) return;
      Array.prototype.forEach.call(group.querySelectorAll('.chip'), function (c) {
        c.setAttribute('aria-pressed', String(c.classList.contains('is-active')));
      });
    }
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
        if (shown === 0) status.textContent = MSG.emptyArticles;
        else if (state.area === 'all' && state.type === 'all') status.textContent = MSG.allArticles.replace('%d', shown);
        else status.textContent = MSG.filteredArticles.replace('%d', shown);
      }
    }
    Array.prototype.forEach.call(chips, function (chip) {
      chip.setAttribute('aria-pressed', String(chip.classList.contains('is-active')));
      chip.addEventListener('click', function () {
        var group = chip.closest('.filter-chips');
        var kind = group ? group.getAttribute('data-filter-kind') : '';
        if (!kind) return;
        // 只清除所属分组的选中状态，避免影响另一维的"全部"
        Array.prototype.forEach.call(group.querySelectorAll('.chip'), function (c) {
          c.classList.toggle('is-active', c === chip);
        });
        syncPressed(group);
        state[kind] = chip.getAttribute('data-filter') || 'all';
        applyFilter();
      });
    });
    function applyHash() {
      var hash = (location.hash || '').replace('#', '');
      if (hash.indexOf('f-') !== 0) return;
      var target = document.getElementById(hash);
      if (!target || !target.classList.contains('chip')) return;
      var group = target.closest('.filter-chips');
      if (!group) return;
      Array.prototype.forEach.call(group.querySelectorAll('.chip'), function (c) {
        c.classList.toggle('is-active', c === target);
      });
      syncPressed(group);
      state[group.getAttribute('data-filter-kind')] = target.getAttribute('data-filter') || 'all';
      applyFilter();
    }
    applyHash();
    window.addEventListener('hashchange', applyHash);
    applyFilter();
  }
})();
