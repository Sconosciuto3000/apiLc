(() => {
  "use strict";
  const preview = document.querySelector(".studio-preview");
  if (!preview) return;
  const svg = preview.querySelector(".scene-image svg");
  if (svg) {
    const ns = "http://www.w3.org/2000/svg";
    const clouds = document.createElementNS(ns, "g");
    clouds.setAttribute("class", "landscape-clouds");
    clouds.setAttribute("fill", "none");
    clouds.setAttribute("stroke", "#a9b6ff");
    clouds.setAttribute("stroke-width", "1.4");
    clouds.setAttribute("stroke-linecap", "round");
    clouds.setAttribute("opacity", ".65");
    ["M62 49h43m9 0h15", "M157 72h32m8 0h13"].forEach(d => {
      const path = document.createElementNS(ns, "path");
      path.setAttribute("d", d);
      clouds.append(path);
    });
    svg.insertBefore(clouds, svg.querySelector(".landscape-sun"));
    const front = svg.querySelector(".landscape-front");
    if (front) {
      const glints = document.createElementNS(ns, "g");
      glints.setAttribute("class", "water-glints");
      glints.setAttribute("fill", "none");
      glints.setAttribute("stroke", "#d6c6ff");
      glints.setAttribute("stroke-width", "1.5");
      ["M35 171 Q130 161 230 171 T425 171", "M60 181 Q145 172 230 181 T400 181"].forEach(d => {
        const path = document.createElementNS(ns, "path");
        path.setAttribute("d", d);
        glints.append(path);
      });
      front.append(glints);
    }
  }
  const video = preview.querySelector(".scene-video");
  if (video) {
    const timeline = document.createElement("div");
    timeline.className = "video-timeline";
    const progress = document.createElement("i");
    timeline.append(progress);
    video.append(timeline);
  }
  const syncVisibility = () => preview.classList.toggle("scene-paused", document.hidden);
  document.addEventListener("visibilitychange", syncVisibility);
  syncVisibility();
})();
