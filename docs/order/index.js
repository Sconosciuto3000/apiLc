const tipo = document.getElementById("content-tipo");
const durata = document.getElementById("content-durata");
const prompt = document.getElementById("content-prompt");
const totale = document.getElementById("content-totale");
const counter = document.getElementById("counter");

let old_tipo = "";
let old_durata = false;
let old_prompt = "";

function check() {
    if (document.getElementById("content-tipo").value == "video") {
        document.getElementById("label-durata").style.display = "block";
    } else {
        document.getElementById("label-durata").style.display = "none";
        document.getElementById("content-durata").checked = false;
        totale.textContent = "Totale: 0";
    }
}

function aggiorna_totale() {
    let n_frasi = prompt.value
            .trim()
            .split("\n")
            .map(f => f.trim())
            .filter(f => f.length > 0)
            .length;
    let n_frasi_musica = prompt.value
            .trim()
            .split("###")
            .map(f => f.trim())
            .filter(f => f.length > 0)
            .length;
    if (durata.checked == true) {
        let prezzo = (n_frasi/12).toFixed(2);
        if (Number(prezzo) < 1) {
            totale.textContent = "Totale: 1.- EUR";
        } else {
            totale.textContent = "Totale: " + prezzo + " EUR";
        }
    } else if (tipo.value == "img") {
        let prezzo = (n_frasi * 0.01).toFixed(2);
        if (Number(prezzo) < 1) {
            totale.textContent = "Totale: 1.- EUR";
        } else {
            totale.textContent = `Totale: ${prezzo} EUR`;
        }
    }
    let durata_video = n_frasi * 10;
    if (tipo.value == "img") {
        counter.innerHTML = `Immagini: ${n_frasi}`;
    } else {
        counter.innerHTML = `Frasi: ${n_frasi}<br>Durata: ${durata_video} secondi`
    }
    if (tipo.value == "music") {
        counter.innerHTML = `Numero di canzoni: ${(n_frasi_musica / 2).toFixed(0)}`
    }
}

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
    console.log(dati.url)
}

async function enchant_prompt() {
    if (prompt.value == "") {
        prompt.value = "Inserisci un prompt";
        return;
    }

    const prompt_invio = prompt.value;
    const tipo_invio = tipo.value;

    prompt.disabled = true;

    const risposta = await fetch("https://api.apilc.ch/prompt_generator", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            prompt: prompt_invio,
            tipo: tipo_invio
        })
    });

    const dati = await risposta.json()
    if (dati.prompt) {
        prompt.value = dati.prompt;
        prompt.disabled = false
    } else {
        document.getElementById("enchant_prompt").innerHTML = "Errore";
        prompt.disabled = false
    }
}
tipo.addEventListener("change", aggiorna_totale);
durata.addEventListener("change", aggiorna_totale);
prompt.addEventListener("input", aggiorna_totale);