const ordine = document.getElementById("content-order");
const token = document.getElementById("content-token");

const output_p = document.getElementById("content-output");
const download_b = document.getElementById("content-download");

function new_order() {
    const parametri = new URLSearchParams(window.location.search);
    const token = parametri.get("token");
    const order = parametri.get("order");

    if (token && order) {
        //console.log("Token trovato");
        document.getElementById("content-token").value = token;
        document.getElementById("content-order").value = order;
        output_p.textContent = "Salvare ordine e token!";
        output_p.style.color = "white";
    } else {
        //console.log("Token non trovato");
    }
}

async function unlock_file() {
    const risposta = await fetch("https://fill-plastic-voice-ethernet.trycloudflare.com/download", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            order: String(ordine.value),
            token: String(token.value)
        })
    });

    const dati = await risposta.json()
    if (dati.status == "ok") {
        output_p.textContent = "File pronto";
        output_p.style.color = "green";
        download_b.onclick = function() {window.location.replace(`https://fill-plastic-voice-ethernet.trycloudflare.com/download/${token.value}`)}
        download_b.style.display = "block"
    } else {
        output_p.textContent = `Errore: ${dati.detail}`;
        output_p.style.color = "red";
    }
}
new_order()