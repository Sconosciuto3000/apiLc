const tipo = document.getElementById("content-tipo");
const durata = document.getElementById("content-durata");
const prompt = document.getElementById("content-prompt");
const totale = document.getElementById("content-totale");
const quantita = document.getElementById("content-quantita");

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

async function aggiorna_totale() {
    const righe = prompt.value
        .split("\n")
        .map(riga => riga.trim())
        .filter(riga => riga.length > 0);
    if (tipo.value != old_tipo || durata.checked != old_durata || prompt.value != old_prompt) {
        if (durata.checked == true) {
            let n_frasi = prompt.value
                .trim()
                .split(/(?<=[.!?])\s+/)
                .map(f => f.trim())
                .filter(f => f.length > 0)
                .length;
            let prezzo = (n_frasi/12).toFixed(2);
            if (Number(prezzo) < 1) {
                totale.textContent = "Totale: 1.- EUR";
            } else {
                totale.textContent = "Totale: " + prezzo + " EUR";
            }
        } else {
            /*let totale_prezzo = righe.lenght * 0.01
            if (totale_prezzo < 1) {
                totale.textContent = "Prezzo: 1.- EUR";
            } else {
                totale.textContent = "Totale: " + totale + " EUR";
            }*/
           totale.textContent = "Totale: 1.- EUR"
        }
    }
}

async function checkout() {
    const righe = prompt.value
        .split("\n")
        .map(riga => riga.trim())
        .filter(riga => riga.length > 0);
    if (prompt.value == "") {
        prompt.value = "Inserisci un prompt";
        return;
    }

    const durata_invio = durata.checked;
    const prompt_invio = prompt.value;

    const risposta = await fetch("https://api.apilc.ch/order", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            tipo: tipo.value,
            quantita: 1,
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
tipo.addEventListener("change", aggiorna_totale);
durata.addEventListener("change", aggiorna_totale);
prompt.addEventListener("input", aggiorna_totale);