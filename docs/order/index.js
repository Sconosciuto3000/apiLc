const tipo = document.getElementById("content-tipo");
const durata = document.getElementById("content-durata");
const prompt = document.getElementById("content-prompt");
const totale = document.getElementById("content-totale");
const counter = document.getElementById("counter");

let old_tipo = "";
let old_durata = false;
let old_prompt = "";

async function checkout() {
    if (prompt.value == "") {
        prompt.value = "Inserisci un prompt";
        return;
    }

    let n_frasi = prompt.value
            .trim()
            .split("\n")
            .map(f => f.trim())
            .filter(f => f.length > 0)
            .length;


    const durata_invio = durata.checked;
    const prompt_invio = prompt.value;

    if (tipo.value == "music") {
        n_frasi = 1
    }
    const risposta = await fetch("https://api.apilc.ch/order", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            tipo: tipo.value,
            quantita: n_frasi,
            prompt: prompt_invio,
            durata: durata_invio
        })
    });

    const dati = await risposta.json();
    if (dati.url) {
        window.location.href = dati.url
    }
    return Boolean(dati.url);
}
