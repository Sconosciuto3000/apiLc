(() => {
  "use strict";
  const form = document.getElementById("prompt-builder");
  if (!form) return;
  const type = document.getElementById("builder-type");
  const description = document.getElementById("builder-description");
  const style = document.getElementById("builder-style");
  const styleGroup = document.getElementById("style-group");
  const output = document.getElementById("builder-output");
  const copy = document.getElementById("builder-copy");
  const status = document.getElementById("builder-status");
  const en = document.documentElement.lang.startsWith("en");
  function update() {
    const music = type.value === "music";
    styleGroup.hidden = !music;
    style.required = music;
    const body = description.value.split(/\r?\n/).map(s => s.trim()).filter(Boolean);
    output.value = music
      ? (style.value.trim() && body.length ? "###" + style.value.trim() + "###" + body.join("\n") : "")
      : body.join("\n");
    copy.disabled = !output.value;
    status.textContent = "";
  }
  form.addEventListener("input", update);
  type.addEventListener("change", update);
  form.addEventListener("submit", event => { event.preventDefault(); update(); });
  copy.addEventListener("click", async () => {
    if (!output.value) return;
    try {
      await navigator.clipboard.writeText(output.value);
      status.textContent = en ? "Copied." : "Copiato.";
    } catch {
      output.focus();
      output.select();
      status.textContent = en ? "Text selected. Copy it with your device’s copy command." : "Testo selezionato. Usa il comando Copia del dispositivo.";
    }
  });
  update();
})();
