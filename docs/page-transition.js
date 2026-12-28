(() => {
  "use strict";
  const root = document.documentElement;
  const key = "apilc-page-transition";
  const reduced = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : {matches:false};
  let leaving = false, leaveTimer = 0, waitTimer = 0, recoveryTimer = 0, enterTimer = 0;

  function address(url) {
    return url.origin + url.pathname.replace(/\/index\.html$/, "/").replace(/\/$/, "") + url.search;
  }
  function removeStored() {
    try { sessionStorage.removeItem(key); } catch (_) { /* Storage may be unavailable. */ }
  }
  function clearEntrance() {
    clearTimeout(enterTimer);
    root.classList.remove("page-covered", "page-enter");
  }
  function enter() {
    if (!root.classList.contains("page-covered")) return;
    requestAnimationFrame(() => requestAnimationFrame(() => {
      if (!root.classList.contains("page-covered")) return;
      root.classList.remove("page-covered");
      root.classList.add("page-enter");
      enterTimer = setTimeout(clearEntrance, reduced.matches ? 240 : 400);
    }));
  }
  function resetLeave() {
    clearTimeout(leaveTimer); clearTimeout(waitTimer); clearTimeout(recoveryTimer);
    leaveTimer = 0; waitTimer = 0; recoveryTimer = 0;
    leaving = false;
    root.classList.remove("page-leave", "page-waiting");
  }

  // Run in the head so the arriving document starts with the same cover.
  try {
    const saved = JSON.parse(sessionStorage.getItem(key) || "null");
    if (saved && Date.now() - saved.time < 30000 && saved.url === address(new URL(location.href))) {
      root.classList.add("page-covered");
      removeStored();
    } else if (saved && Date.now() - saved.time >= 30000) removeStored();
  } catch (_) { /* Normal navigation remains available without storage. */ }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", enter, {once:true});
  else enter();

  window.addEventListener("click", event => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const link = event.target.closest && event.target.closest("a[href]");
    if (!link || link.hasAttribute("download") || (link.target && link.target.toLowerCase() !== "_self") || link.relList.contains("external")) return;
    let url;
    try { url = new URL(link.href, location.href); } catch (_) { return; }
    if (!/^https?:$/.test(url.protocol) || url.origin !== location.origin || address(url) === address(new URL(location.href))) return;
    if (leaving) { event.preventDefault(); return; }
    try { sessionStorage.setItem(key, JSON.stringify({url:address(url), time:Date.now()})); }
    catch (_) { return; }
    event.preventDefault();
    clearEntrance();
    leaving = true;
    root.classList.add("page-leave");
    leaveTimer = setTimeout(() => {
      leaveTimer = 0;
      try { location.assign(url.href); }
      catch (_) { resetLeave(); removeStored(); return; }
      waitTimer = setTimeout(() => root.classList.add("page-waiting"), 700);
      // Recover if a server returns a download or navigation is cancelled.
      recoveryTimer = setTimeout(() => { resetLeave(); removeStored(); }, 15000);
    }, reduced.matches ? 150 : 280);
  });
  window.addEventListener("keydown", event => {
    if (event.key === "Escape" && leaving && leaveTimer) {
      resetLeave(); removeStored();
    }
  });
  window.addEventListener("pagehide", resetLeave);
  window.addEventListener("pageshow", event => {
    if (!event.persisted) return;
    resetLeave(); clearEntrance(); removeStored();
    root.classList.add("page-covered");
    enter();
  });
})();
