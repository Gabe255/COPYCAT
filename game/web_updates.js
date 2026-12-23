/* Local version checks only. Never reload a running game automatically. */
(() => {
  "use strict";
  // Keep iPad browser pinch/scroll gestures from taking over the game canvas.
  const canvas = document.querySelector("canvas");
  if (canvas) {
    canvas.style.touchAction = "none";
    canvas.style.userSelect = "none";
    canvas.style.webkitUserSelect = "none";
    for (const type of ["touchstart", "touchmove", "gesturestart", "gesturechange"]) {
      canvas.addEventListener(type, event => {
        if (event.cancelable) event.preventDefault();
      }, {passive:false});
    }
  }
  const running = document.querySelector('meta[name="copycat-version"]')?.content;
  if (!running) return;
  let notified = false;
  async function check() {
    if (notified || document.hidden) return;
    try {
      const response = await fetch("./version.json?t=" + Date.now(), {cache:"no-store"});
      if (!response.ok) return;
      const next = await response.json();
      if (!next.version || next.version === running) return;
      notified = true;
      const notice = document.createElement("aside");
      notice.style.cssText = "position:fixed;z-index:9999;top:12px;left:50%;transform:translateX(-50%);max-width:90vw;background:#211833;color:white;border:1px solid #ac8cf3;border-radius:12px;padding:12px;font:14px system-ui;box-shadow:0 4px 16px #0008";
      notice.setAttribute("role","status");
      const message = document.createElement("div");
      message.textContent = "COPYCAT update available. Save and quit to the title screen before refreshing.";
      notice.append(message);
      const later = document.createElement("button");
      later.textContent = "Later";
      later.style.cssText = "margin-top:8px;padding:6px 12px";
      later.onclick = () => notice.remove();
      notice.append(later);
      document.body.append(notice);
    } catch (_) { /* Offline play remains unaffected. */ }
  }
  window.addEventListener("focus", check);
  setInterval(check, 60000);
  setTimeout(check, 5000);
})();
