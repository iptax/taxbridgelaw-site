// 全站访问埋点：生成匿名访客标识，上报一次页面浏览；离页时再上报一次阅读参与汇总。
// 不采集表单内容、Cookie、IP 或任何可识别个人身份的信息。
(function () {
  'use strict';
  var KEY = 'tlb_vid_v1';
  var vid = '';
  try { vid = localStorage.getItem(KEY) || ''; } catch (e) {}
  if (!vid) {
    var bytes = new Uint8Array(8);
    if (window.crypto && window.crypto.getRandomValues) {
      window.crypto.getRandomValues(bytes);
      vid = Array.prototype.map.call(bytes, function (b) {
        return ('0' + b.toString(16)).slice(-2);
      }).join('');
    } else {
      vid = 'v' + Date.now().toString(36) + Math.random().toString(36).slice(2, 10);
    }
    vid = 'v' + vid.replace(/[^a-zA-Z0-9]/g, '').slice(0, 40);
    try { localStorage.setItem(KEY, vid); } catch (e) {}
  }

  var path = location.pathname;
  var start = Date.now();
  var maxScroll = 0;
  var ctaCount = 0;
  var navCount = 0;
  var reported = false;
  var depth = 1;

  // 本次会话已浏览页面数：sessionStorage 在同一标签页的页面跳转间保留。
  try {
    depth = (parseInt(sessionStorage.getItem('tlb_depth') || '0', 10) || 0) + 1;
    if (depth > 50) depth = 50;
    sessionStorage.setItem('tlb_depth', String(depth));
  } catch (e) {}

  var w = window.innerWidth || 0;
  var dev = w < 768 ? 'mobile' : (w < 1024 ? 'tablet' : 'desktop');

  var payload = {
    path: path,
    title: document.title || '',
    ref: document.referrer || '',
    vid: vid,
    w: w,
    lang: (navigator.language || '').slice(0, 20)
  };

  function post(url, body) {
    try {
      var text = JSON.stringify(body);
      if (navigator.sendBeacon) {
        navigator.sendBeacon(url, new Blob([text], { type: 'application/json' }));
      } else {
        fetch(url, {
          method: 'POST', body: text,
          headers: { 'Content-Type': 'application/json' }, keepalive: true
        }).catch(function () {});
      }
    } catch (e) {}
  }

  function send() { post('/api/collect', payload); }
  if (document.readyState === 'complete') send();
  else window.addEventListener('load', send, { once: true });

  // ---- 阅读参与：停留 / 滚动深度 / 咨询互动 / 站内跳转 ----
  function onScroll() {
    var h = document.documentElement.scrollHeight - (window.innerHeight || 0);
    if (h <= 0) { maxScroll = 100; return; }
    var p = Math.round((window.scrollY || window.pageYOffset || 0) / h * 100);
    if (p > maxScroll) maxScroll = Math.min(100, p);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  if (document.readyState === 'complete') onScroll();
  else window.addEventListener('load', onScroll, { once: true });

  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a) return;
    var href = a.getAttribute('href') || '';
    var isCta = href.indexOf('tel:') === 0 ||
      href.indexOf('wechat-contact') !== -1 ||
      href.indexOf('/contact/') === 0 ||
      a.classList.contains('lang-link') ||
      !!a.closest('.mobile-action-bar');
    if (isCta) { ctaCount++; return; }
    if (href.indexOf('/') === 0 && href.indexOf('//') !== 0 && href !== path) navCount++;
  }, true);

  function sendEngage() {
    if (reported) return;
    reported = true;
    post('/api/engage', {
      path: path,
      vid: vid,
      dur: Math.min(600, Math.max(0, Math.round((Date.now() - start) / 1000))),
      scroll: maxScroll,
      cta: Math.min(99, ctaCount),
      nav: Math.min(99, navCount),
      depth: depth,
      dev: dev
    });
  }
  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'hidden') sendEngage();
  });
  window.addEventListener('pagehide', sendEngage);
})();
