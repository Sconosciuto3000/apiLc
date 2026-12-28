(() => {
  "use strict";
  const preview = document.querySelector(".studio-preview");
  if (preview) {
    const tabs = [...preview.querySelectorAll("button[data-mode]")];
    tabs.forEach(button => button.addEventListener("click", () => {
      preview.dataset.mode = button.dataset.mode;
      tabs.forEach(tab => tab.setAttribute("aria-pressed", String(tab === button)));
    }));
    if (document.documentElement.lang.startsWith("it")) {
      tabs[0].textContent = "Immagini";
      tabs[2].textContent = "Musica";
    } else {
      tabs[0].textContent = "Images";
      tabs[2].textContent = "Music";
    }
  }
  const path = location.pathname.replace(/index\.html$/, "").replace(/\/$/, "") || "/";
  document.querySelectorAll(".site-nav a").forEach(link => {
    if ((link.pathname.replace(/\/$/, "") || "/") === path) link.setAttribute("aria-current", "page");
  });
  const status = document.createElement("div");
  status.id = "navigation-status";
  status.hidden = true;
  status.setAttribute("role", "status");
  const spinner = document.createElement("span");
  spinner.className = "nav-spinner";
  spinner.setAttribute("aria-hidden", "true");
  status.append(spinner, document.createTextNode(document.documentElement.lang.startsWith("en") ? "Loading…" : "Caricamento…"));
  document.body.append(status);
  let timer;
  document.addEventListener("click", event => {
    const link = event.target.closest("a[href]");
    if (!link || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || link.target || link.hasAttribute("download")) return;
    const url = new URL(link.href, location.href);
    if (url.origin !== location.origin || url.pathname === location.pathname || !/^https?:$/.test(url.protocol)) return;
    clearTimeout(timer);
    timer = setTimeout(() => { status.hidden = false; }, 180);
  });
  const reset = () => { clearTimeout(timer); status.hidden = true; };
  window.addEventListener("pageshow", reset);
  window.addEventListener("pagehide", reset);
})();
