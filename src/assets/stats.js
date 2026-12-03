// 全站访问埋点：生成匿名访客标识并向 /api/collect 上报一次页面浏览。
// 不采集表单内容、Cookie、IP 或任何可识别个人身份的信息。
(function () {
  'use strict';
  var KEY = 'tlb_vid_v1';
  var vid = '';
  try {
    vid = localStorage.getItem(KEY) || '';
  } catch (e) {}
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

  var payload = {
    path: location.pathname,
    title: document.title || '',
    ref: document.referrer || '',
    vid: vid,
    w: window.innerWidth || 0,
    lang: (navigator.language || '').slice(0, 20)
  };

  function send() {
    try {
      var body = JSON.stringify(payload);
      if (navigator.sendBeacon) {
        navigator.sendBeacon('/api/collect', new Blob([body], { type: 'application/json' }));
      } else {
        fetch('/api/collect', {
          method: 'POST',
          body: body,
          headers: { 'Content-Type': 'application/json' },
          keepalive: true
        }).catch(function () {});
      }
    } catch (e) {}
  }

  if (document.readyState === 'complete') send();
  else window.addEventListener('load', send, { once: true });
})();
