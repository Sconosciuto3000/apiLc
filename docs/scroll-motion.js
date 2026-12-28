(() => {
  "use strict";
  const page = document.querySelector(".landing-page");
  if (!page) {
    // Reveal only content below the initial viewport on reading pages.
    const items = document.querySelectorAll(".inner-page .prose > section, .inner-page .card");
    if (!items.length || !("IntersectionObserver" in window)) return;
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        entry.target.classList.remove("reveal-pending");
        entry.target.classList.add("reveal-visible");
        observer.unobserve(entry.target);
      });
    }, {rootMargin:"0px 0px 24px 0px"});
    items.forEach(item => {
      if (item.getBoundingClientRect().top <= window.innerHeight + 24) return;
      item.classList.add("reveal-pending");
      observer.observe(item);
    });
    document.addEventListener("focusin", event => {
      const item = event.target.closest(".reveal-pending");
      if (!item) return;
      item.classList.remove("reveal-pending");
      item.classList.add("reveal-visible");
      observer.unobserve(item);
    });
    return;
  }
  const main = page && page.querySelector("main");
  const hero = main && main.querySelector(".void-hero");
  const flow = main && main.querySelector(".landing-flow");
  if (!hero || !flow) return;
  const studio = flow.querySelector("#studio");
  const formats = flow.querySelector("#formats");
  const guides = formats && formats.nextElementSibling;
  const ideas = flow.querySelector(".use-cases");
  const faq = flow.querySelector(".faq-list");
  if (!studio || !formats || !guides || !ideas || !faq) return;
  if (!guides.id) guides.id = "guides";
  if (!ideas.id) ideas.id = "use-cases";
  if (!faq.id) faq.id = "faq";
  const nodes = [hero, studio, formats, guides, ideas, faq];
  const en = document.documentElement.lang.indexOf("en") === 0;
  const names = en ? ["Introduction", "Studio", "Formats", "Guides", "Ideas", "Questions"]
    : ["Introduzione", "Studio", "Formati", "Guide", "Idee", "Domande"];
  const reduced = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : {matches:false};
  const clouds = page.querySelector(".gas-field");
  let track, stage, scenes = [], markers = [], buttons = [], active = -1;
  let start = 0, distance = 1, frame = 0, idleTimer = 0, assistTimer = 0;
  let assistTarget = null, input = null, lastY = window.pageYOffset, touchY = null, touchPageY = 0;

  function clamp(n, min, max) { return Math.max(min, Math.min(max, n)); }
  function smooth(t) { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); }
  function sceneY(i) { return start + distance * i / (nodes.length - 1); }
  function progress(y) { return clamp((y - start) / distance * (nodes.length - 1), 0, nodes.length - 1); }
  function schedule() { if (!frame) frame = requestAnimationFrame(render); }
  function render() {
    frame = 0;
    if (!track) return;
    const y = window.pageYOffset;
    const p = progress(y);
    const index = Math.round(p);
    // The title is tied directly to the native scroll position.
    scenes[0].style.opacity = String(1 - smooth(p / .5));
    if (clouds && !reduced.matches) {
      clouds.style.setProperty("--cloud-offset", Math.min(55, Math.max(0, y) * .06) + "px");
    }
    if (index !== active) {
      if (active >= 0 && scenes[active].contains(document.activeElement)) stage.focus({preventScroll:true});
      if (active >= 0) nodes[active].scrollTop = 0;
      active = index;
      stage.dataset.active = String(index);
      scenes.forEach((scene, i) => {
        scene.classList.toggle("scene-active", i === index);
        scene.setAttribute("aria-hidden", String(i !== index));
        if ("inert" in scene) scene.inert = i !== index;
        else setFocusable(scene, i === index);
      });
      buttons.forEach((button, i) => {
        if (i === index) button.setAttribute("aria-current", "step");
        else button.removeAttribute("aria-current");
      });
      const next = stage.querySelector(".story-next");
      if (next) next.textContent = index === nodes.length - 1
        ? (en ? "Continue ↓" : "Continua ↓") : (en ? "Next →" : "Avanti →");
    }
  }
  function setFocusable(scene, enabled) {
    const items = scene.querySelectorAll("a[href],button,input,select,textarea,summary,[tabindex]");
    Array.prototype.forEach.call(items, item => {
      if (!enabled) {
        if (!item.hasAttribute("data-story-tab")) item.setAttribute("data-story-tab", item.getAttribute("tabindex") || "");
        item.setAttribute("tabindex", "-1");
      } else if (item.hasAttribute("data-story-tab")) {
        const old = item.getAttribute("data-story-tab");
        if (old) item.setAttribute("tabindex", old); else item.removeAttribute("tabindex");
        item.removeAttribute("data-story-tab");
      }
    });
  }
  function clearAssist() {
    clearTimeout(idleTimer); clearTimeout(assistTimer);
    idleTimer = 0; assistTimer = 0; assistTarget = null; input = null;
  }
  function moveTo(y) {
    clearAssist();
    const max = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
    const target = clamp(y, 0, max);
    if (Math.abs(target - window.pageYOffset) < 2) return;
    assistTarget = target;
    // Let the browser own the scroll animation and interrupt it on new input.
    try { window.scrollTo({top:target, behavior:"smooth"}); }
    catch (_) { window.scrollTo(0, target); }
    assistTimer = setTimeout(clearAssist, 1600);
    schedule();
  }
  function settle() {
    idleTimer = 0;
    if (!track || !input || assistTarget !== null) return;
    const intent = input; input = null;
    const y = window.pageYOffset;
    if (y < start || y > start + distance || Math.abs(y - intent.start) < 12) return;
    const p = progress(y), initial = progress(intent.start);
    if (Math.abs(p - initial) < .10) return;
    const nearest = Math.round(p), initialScene = Math.round(initial);
    const dest = nearest !== initialScene ? nearest : (intent.dir > 0 ? Math.floor(p) + 1 : Math.ceil(p) - 1);
    if (dest < 0 || dest >= nodes.length) return;
    const target = sceneY(dest);
    if ((target - y) * intent.dir > 2) moveTo(target);
  }
  function onScroll() {
    if (!track) return;
    const y = window.pageYOffset;
    schedule();
    if (assistTarget !== null) {
      if (Math.abs(y - assistTarget) < 3) clearAssist();
    } else if (input && Math.abs(y - lastY) > .5) {
      input.dir = y > lastY ? 1 : -1;
      clearTimeout(idleTimer);
      idleTimer = setTimeout(settle, 190);
    }
    lastY = y;
  }
  function onWheel(event) {
    if (event.ctrlKey || event.metaKey || !event.deltaY || Math.abs(event.deltaX) > Math.abs(event.deltaY)) return;
    const now = performance.now();
    if (assistTarget !== null) clearAssist();
    if (!input || now - input.time > 240 || input.kind !== "wheel") {
      input = {kind:"wheel", start:window.pageYOffset, dir:event.deltaY > 0 ? 1 : -1, time:now};
    } else input.time = now;
  }
  function measure() {
    if (!track) return;
    const height = stage.offsetHeight || window.innerHeight;
    track.style.height = Math.round(height * (1 + (nodes.length - 1) * .8)) + "px";
    start = track.getBoundingClientRect().top + window.pageYOffset;
    distance = Math.max(1, track.offsetHeight - height);
    lastY = window.pageYOffset;
    schedule();
  }
  function followHash() {
    if (!track) return;
    const id = location.hash.slice(1);
    const i = nodes.findIndex(node => node.id && node.id === id);
    if (i >= 0) { clearAssist(); window.scrollTo(0, sceneY(i)); schedule(); }
  }
  function enable() {
    if (track || window.innerHeight < 300) return;
    track = document.createElement("div"); track.className = "story-track";
    stage = document.createElement("div"); stage.className = "story-stage"; stage.tabIndex = -1;
    track.appendChild(stage);
    markers = nodes.map(node => { const m = document.createComment("story position"); node.parentNode.insertBefore(m, node); return m; });
    markers[0].parentNode.insertBefore(track, markers[0].nextSibling);
    scenes = nodes.map((node, i) => {
      const scene = document.createElement("div"); scene.className = "story-scene story-scene-" + i;
      node.classList.remove("reveal-pending", "reveal-visible");
      scene.appendChild(node); stage.appendChild(scene); return scene;
    });
    const nav = document.createElement("nav"); nav.className = "story-nav";
    nav.setAttribute("aria-label", en ? "Explore sections" : "Esplora le sezioni");
    buttons = names.map((name, i) => {
      const button = document.createElement("button"); button.type = "button";
      button.textContent = "0" + (i + 1); button.setAttribute("aria-label", name);
      button.addEventListener("click", () => moveTo(sceneY(i)));
      nav.appendChild(button); return button;
    });
    const next = document.createElement("button"); next.type = "button"; next.className = "story-next";
    next.addEventListener("click", () => moveTo(active < nodes.length - 1 ? sceneY(active + 1) : start + track.offsetHeight));
    nav.appendChild(next); stage.appendChild(nav);
    page.classList.add("story-ready"); active = -1;
    measure(); followHash();
  }
  function disable() {
    if (!track) return;
    clearAssist();
    nodes.forEach((node, i) => { if ("inert" in scenes[i]) scenes[i].inert = false; else setFocusable(scenes[i], true); markers[i].parentNode.replaceChild(node, markers[i]); });
    track.parentNode.removeChild(track); page.classList.remove("story-ready");
    track = null; scenes = []; buttons = []; active = -1;
  }
  document.addEventListener("click", event => {
    const link = event.target.closest && event.target.closest("a[href^='#']");
    if (!track || !link || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const i = nodes.findIndex(node => node.id && "#" + node.id === link.getAttribute("href"));
    if (i >= 0) { event.preventDefault(); moveTo(sceneY(i)); history.pushState(null, "", "#" + nodes[i].id); }
  });
  window.addEventListener("wheel", onWheel, {passive:true});
  window.addEventListener("scroll", onScroll, {passive:true});
  window.addEventListener("pointerdown", clearAssist, {passive:true});
  window.addEventListener("keydown", clearAssist);
  window.addEventListener("touchstart", event => {
    clearAssist(); touchY = event.touches.length === 1 ? event.touches[0].clientY : null;
    touchPageY = window.pageYOffset;
  }, {passive:true});
  window.addEventListener("touchend", event => {
    if (touchY !== null && event.changedTouches.length) {
      const delta = touchY - event.changedTouches[0].clientY;
      if (Math.abs(delta) > 35) {
        input = {kind:"touch", start:touchPageY, dir:delta > 0 ? 1 : -1, time:performance.now()};
        clearTimeout(idleTimer); idleTimer = setTimeout(settle, 220);
      }
    }
    touchY = null;
  }, {passive:true});
  window.addEventListener("resize", () => { if (window.innerHeight < 300) disable(); else if (!track) enable(); else measure(); }, {passive:true});
  window.addEventListener("hashchange", followHash);
  window.addEventListener("pageshow", () => { if (track) measure(); });
  enable();
})();
