(function () {
  const key = 'medical-monitor-unlocked';
  try { if (localStorage.getItem(key) === 'yes') return; } catch (_) {}
  document.documentElement.style.visibility = 'hidden';
  function show() {
    const overlay = document.createElement('div');
    overlay.style.cssText = 'position:fixed;inset:0;z-index:2147483647;display:grid;place-items:center;background:#102b3c;color:#173743;visibility:visible;font:16px system-ui,sans-serif;padding:20px';
    overlay.innerHTML = '<form style="width:min(360px,100%);background:white;border-radius:12px;padding:28px;box-shadow:0 12px 50px #0004"><h1 style="font-size:22px;margin:0 0 10px">医疗采购观察</h1><p>请输入分享密码</p><label for="access-password">密码</label><input id="access-password" type="password" inputmode="numeric" autocomplete="off" style="display:block;width:100%;box-sizing:border-box;padding:10px;margin:8px 0 12px;font-size:16px"><button style="background:#096f68;color:white;border:0;border-radius:6px;padding:10px 20px;font-size:16px">进入网站</button><p role="alert" style="color:#a72525"></p></form>';
    document.body.append(overlay);
    overlay.querySelector('form').addEventListener('submit', function (event) {
      event.preventDefault();
      if (overlay.querySelector('input').value !== '520') {
        overlay.querySelector('[role=alert]').textContent = '密码不正确，请重新输入。';
        return;
      }
      try { localStorage.setItem(key, 'yes'); } catch (_) {}
      document.documentElement.style.visibility = '';
      overlay.remove();
    });
    overlay.querySelector('input').focus();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', show, {once:true});
  else show();
})();
