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
  // Session-only counters; never store event contents, coordinates, URLs or identifiers.
  const counters = {browserErrors:0, rejectedPromises:0, graphicsLosses:0, touchCancels:0, frameStalls:0};
  const bump = key => { counters[key] = Math.min(9999, counters[key] + 1); };
  window.addEventListener("error", () => bump("browserErrors"), true);
  window.addEventListener("unhandledrejection", () => bump("rejectedPromises"));
  if (canvas) {
    canvas.addEventListener("webglcontextlost", () => bump("graphicsLosses"));
    canvas.addEventListener("touchcancel", () => bump("touchCancels"), {passive:true});
  }
  let lastFrame = 0;
  let lastStall = -10000;
  function frame(now) {
    if (!document.hidden && lastFrame && now - lastFrame > 500 && now - lastStall > 2000) {
      bump("frameStalls");
      lastStall = now;
    }
    lastFrame = document.hidden ? 0 : now;
    requestAnimationFrame(frame);
  }
  document.addEventListener("visibilitychange", () => { lastFrame = 0; });
  requestAnimationFrame(frame);
  // Read-only aggregate snapshot for the in-game report preview.
  Object.defineProperty(window, "copycatDiagnostics", {
    value: () => JSON.stringify({...counters}), writable:false, configurable:false
  });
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
