(() => {
  "use strict";
  const search = document.getElementById("content-search");
  const output = document.getElementById("content-output");
  const download = document.getElementById("content-download");
  if (search && output && download) {
    let timer;
    const finish = () => {
      clearTimeout(timer);
      search.classList.remove("is-working");
      search.removeAttribute("aria-busy");
    };
    const changes = new MutationObserver(finish);
    changes.observe(output, { childList: true, characterData: true, subtree: true });
    changes.observe(download, { attributes: true, attributeFilter: ["style", "hidden"] });
    search.addEventListener("click", () => {
      finish();
      search.classList.add("is-working");
      search.setAttribute("aria-busy", "true");
      timer = setTimeout(finish, 20000);
    }, true);
  }
})();
