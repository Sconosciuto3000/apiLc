(() => {
  "use strict";
  const type = document.getElementById("content-tipo");
  const duration = document.getElementById("content-durata");
  const durationLabel = document.getElementById("label-durata");
  const promptField = document.getElementById("content-prompt");
  const enhance = document.getElementById("enchant_prompt");
  const submit = document.getElementById("content-redirect");
  const total = document.getElementById("content-totale");
  const counter = document.getElementById("counter");
  const en = document.documentElement.lang.startsWith("en");
  const copy = en ? {
    empty: "Enter a prompt first.", loading: "Improving your prompt…",
    done: "Prompt updated.", error: "Could not improve the prompt. Please try again.",
    checkoutError: "Could not continue to checkout. Please try again.",
    images: "Images", scenes: "Scenes", seconds: "seconds", songs: "Songs",
    estimate: "Estimated total", checkout: "Total shown at checkout", musicFormat: "Use ###style###lyrics, including the first ###."
  } : {
    empty: "Inserisci prima un prompt.", loading: "Miglioramento del prompt…",
    done: "Prompt aggiornato.", error: "Impossibile migliorare il prompt. Riprova.",
    checkoutError: "Impossibile proseguire al pagamento. Riprova.",
    images: "Immagini", scenes: "Scene", seconds: "secondi", songs: "Brani",
    estimate: "Totale stimato", checkout: "Totale al pagamento", musicFormat: "Usa ###stile###testo, includendo i primi ###."
  };
  const status = document.createElement("p");
  status.className = "form-status";
  status.setAttribute("role", "status");
  status.setAttribute("aria-live", "polite");
  document.getElementById("p_enchant").after(status);
  let busy = false;
  function message(text, state = "") {
    status.textContent = text;
    status.dataset.state = state;
  }
  function update() {
    const lines = promptField.value.split(/\r?\n/).filter(line => line.trim()).length;
    const video = type.value === "video";
    durationLabel.style.display = video ? "block" : "none";
    if (!video) duration.checked = false;
    if (type.value === "music") {
      counter.textContent = copy.songs + ": " + (promptField.value.trim() ? 1 : 0);
      total.textContent = copy.checkout;
    } else {
      counter.textContent = video
        ? copy.scenes + ": " + lines + " · " + (lines * 10) + " " + copy.seconds
        : copy.images + ": " + lines;
      const amount = video ? lines / 12 : lines * 0.01;
      total.textContent = copy.estimate + ": " + (lines ? Math.max(1, amount).toFixed(2) : "0.00") + " EUR";
    }
  }
  function setBusy(value) {
    busy = value;
    enhance.disabled = value;
    submit.disabled = value;
    type.disabled = value;
    duration.disabled = value;
    promptField.readOnly = value;
    enhance.classList.toggle("is-loading", value);
    enhance.setAttribute("aria-busy", String(value));
  }
  function validate() {
    if (promptField.value.trim()) return true;
    message(copy.empty, "error");
    promptField.focus();
    return false;
  }
  enhance.addEventListener("click", async () => {
    if (busy || !validate()) return;
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 60000);
    setBusy(true);
    message(copy.loading, "loading");
    try {
      const response = await fetch("https://api.apilc.ch/prompt_generator", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prompt: promptField.value, tipo: type.value }),
        signal: controller.signal
      });
      if (!response.ok) throw new Error("Request failed");
      const data = await response.json();
      if (typeof data.prompt !== "string" || !data.prompt.trim()) throw new Error("Empty response");
      promptField.value = type.value === "music" && !data.prompt.trimStart().startsWith("###")
        ? "###" + data.prompt.trimStart() : data.prompt;
      message(copy.done, "success");
      update();
    } catch {
      message(copy.error, "error");
    } finally {
      clearTimeout(timer);
      setBusy(false);
    }
  });
  submit.addEventListener("click", async () => {
    if (busy || !validate()) return;
    if (type.value === "music") {
      const parts = promptField.value.split("###");
      if (parts.length < 3 || parts[0].trim() || !parts[1].trim() || !parts.slice(2).join("###").trim()) {
        message(copy.musicFormat, "error");
        promptField.focus();
        return;
      }
    }
    submit.disabled = true;
    enhance.disabled = true;
    busy = true;
    try {
      const continued = await checkout();
      if (!continued) message(copy.checkoutError, "error");
    } catch {
      message(copy.checkoutError, "error");
    } finally {
      busy = false;
      submit.disabled = false;
      enhance.disabled = false;
    }
  });
  type.addEventListener("change", () => { message(""); update(); });
  duration.addEventListener("change", update);
  promptField.addEventListener("input", () => { message(""); update(); });
  update();
})();
