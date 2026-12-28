(() => {
  "use strict";
  const slots = [...document.querySelectorAll("[data-ad-src]")];
  if (!slots.length) return;

  const near = new Set();
  let lastScroll = -Infinity;
  let scheduled = false;
  let retryTimer;
  const idle = window.requestIdleCallback
    ? callback => window.requestIdleCallback(callback, { timeout: 1500 })
    : callback => window.setTimeout(callback, 100);

  function retry() {
    clearTimeout(retryTimer);
    retryTimer = window.setTimeout(schedule, 300);
  }

  function schedule() {
    if (scheduled || !near.size) return;
    scheduled = true;
    idle(() => {
      scheduled = false;
      if (performance.now() - lastScroll < 250) {
        retry();
        return;
      }
      for (const slot of [...near]) {
        near.delete(slot);
        if (!slot.dataset.adSrc) continue;
        const script = document.createElement("script");
        script.src = slot.dataset.adSrc;
        script.async = true;
        script.dataset.cfasync = "false";
        slot.removeAttribute("data-ad-src");
        document.head.appendChild(script);
      }
      if (!document.querySelector("[data-ad-src]")) {
        observer?.disconnect();
        window.removeEventListener("scroll", onScroll);
      }
    });
  }

  function onScroll() {
    lastScroll = performance.now();
    if (near.size) retry();
  }

  const observer = "IntersectionObserver" in window
    ? new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.isIntersecting) near.add(entry.target);
        else near.delete(entry.target);
      }
      schedule();
    }, { rootMargin: "800px 0px" })
    : null;

  window.addEventListener("scroll", onScroll, { passive: true });
  if (observer) slots.forEach(slot => observer.observe(slot));
  else {
    slots.forEach(slot => near.add(slot));
    if (document.readyState === "complete") schedule();
    else window.addEventListener("load", schedule, { once: true });
  }
})();
